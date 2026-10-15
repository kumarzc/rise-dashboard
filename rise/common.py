"""Shared helpers for the ingestion layer and the project adapters."""
from __future__ import annotations
import re, glob, io
from dataclasses import dataclass, field
from pathlib import Path
import numpy as np
import pandas as pd
import yaml

from .schema import ROOT, metric_ids

TEXT_EXT = {".md", ".txt", ".html"}
TABLE_EXT = {".csv", ".xlsx"}


# ----------------------------------------------------------------------------- loader
class Loader:
    """Parses any supported file under a project folder once and caches it.
    csv/xlsx -> DataFrame(s); md/txt/html/docx -> text."""

    def __init__(self, folder: Path):
        self.folder = Path(folder)
        self._cache: dict[str, object] = {}

    def path(self, rel: str) -> Path:
        p = self.folder / rel
        if p.exists():
            return p
        hits = list(self.folder.glob(rel))
        if not hits:
            raise FileNotFoundError(f"{rel} not found under {self.folder}")
        return hits[0]

    def has(self, rel: str) -> bool:
        try:
            self.path(rel)
            return True
        except FileNotFoundError:
            return False

    def table(self, rel: str, sheet=0) -> pd.DataFrame:
        key = f"{rel}|{sheet}"
        if key not in self._cache:
            p = self.path(rel)
            if p.suffix.lower() == ".csv":
                self._cache[key] = pd.read_csv(p, encoding="utf-8-sig")
            else:
                self._cache[key] = pd.read_excel(p, sheet_name=sheet)
        return self._cache[key].copy()

    def text(self, rel: str) -> str:
        p = self.path(rel)
        if p.suffix.lower() == ".docx":
            return docx_text(p)
        raw = p.read_text(encoding="utf-8", errors="replace")
        if p.suffix.lower() == ".html":
            raw = re.sub(r"<(script|style).*?</\1>", " ", raw, flags=re.S)
            raw = re.sub(r"<[^>]+>", " ", raw)
            raw = re.sub(r"\s+", " ", raw)
        return raw

    def files(self):
        for p in sorted(self.folder.rglob("*")):
            if p.is_file() and not p.name.startswith(".") and "__MACOSX" not in p.parts:
                yield p


def docx_text(path: Path) -> str:
    import docx
    d = docx.Document(str(path))
    parts = [p.text for p in d.paragraphs if p.text.strip()]
    for t in d.tables:
        for r in t.rows:
            parts.append(" | ".join(c.text.strip() for c in r.cells))
    return "\n".join(parts)


def md_tables(text: str) -> list[pd.DataFrame]:
    """Extract GitHub-style markdown tables from text."""
    tables, cur = [], []
    for line in text.splitlines() + [""]:
        if line.strip().startswith("|"):
            cur.append(line.strip())
        else:
            if len(cur) >= 3:
                rows = [[c.strip().strip("*").strip() for c in r.strip("|").split("|")] for r in cur]
                hdr, body = rows[0], [r for r in rows[2:] if len(r) == len(rows[0])]
                if body:
                    tables.append(pd.DataFrame(body, columns=hdr))
            cur = []
    return tables


def num(x, default=np.nan) -> float:
    """Pull the first number out of a string like '72%' or 'NZD 198,400 A'."""
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return default
    if isinstance(x, (int, float, np.number)):
        return float(x)
    m = re.search(r"-?\d[\d,]*\.?\d*", str(x).replace("−", "-"))
    return float(m.group(0).replace(",", "")) if m else default


# ----------------------------------------------------------------------------- project bundle
@dataclass
class Bundle:
    """What every adapter returns. The rest of RISE only ever sees this."""
    project_id: str
    master: dict
    sprints: pd.DataFrame                      # one row per sprint: ids, dates, label_rag, 20 metric columns
    evidence: dict[str, pd.DataFrame] = field(default_factory=dict)   # metric_id -> record-level rows (with sprint_id)
    sources: dict[str, str] = field(default_factory=dict)             # metric_id -> "which files fed it" / derivation
    docs: list[dict] = field(default_factory=list)                    # narrative text for the RAG layer
    notes: list[str] = field(default_factory=list)                    # data-quality / derivation notes
    raw_tables: dict[str, pd.DataFrame] = field(default_factory=dict) # parsed source tables (for the internal store)

    def finalize(self) -> "Bundle":
        s = self.sprints.copy()
        for m in metric_ids():
            if m not in s.columns:
                s[m] = np.nan
        s["sprint_no"] = np.arange(1, len(s) + 1)
        s["project_id"] = self.project_id
        self.sprints = s.reset_index(drop=True)
        return self


# ----------------------------------------------------------------------------- generic helpers
def assign_sprint(dates: pd.Series, sprint_starts: pd.Series, sprint_ids: pd.Series) -> pd.Series:
    """Map each date to the sprint whose start is the latest one <= date (dates before first start -> first)."""
    starts = pd.to_datetime(sprint_starts).reset_index(drop=True)
    ids = list(sprint_ids)
    out = []
    for d in pd.to_datetime(dates):
        if pd.isna(d):
            out.append(None); continue
        k = int((starts <= d).sum()) - 1
        out.append(ids[max(k, 0)])
    return pd.Series(out, index=dates.index)


def run_rate_ratio(s: pd.Series, window: int = 3) -> pd.Series:
    """value / mean(previous `window` values) * 100 ; first sprint = 100 ; NaN where previous mean is 0/NaN."""
    prev = s.shift(1).rolling(window, min_periods=1).mean()
    r = s / prev * 100
    r.iloc[0] = 100.0 if pd.notna(s.iloc[0]) else np.nan
    return r.replace([np.inf, -np.inf], np.nan)


def sev_weight(sev) -> float:
    s = str(sev).lower()
    for k, w in (("critical", 4), ("sev1", 4), ("high", 3), ("major", 3), ("sev2", 3), ("medium", 2), ("moderate", 2), ("sev3", 2), ("low", 1), ("minor", 1), ("sev4", 1)):
        if k in s:
            return w
    return 1.0


def norm_rag(x) -> str | None:
    s = str(x).strip().lower()
    if s in ("green", "on-track", "low", "g"): return "Green"
    if s in ("amber", "at-risk", "medium", "a", "yellow"): return "Amber"
    if s in ("red", "off-track", "high", "critical", "r"): return "Red"
    return None


def _layout_root(folder: Path):
    """Folder that holds the artifact-blueprint layout (it contains 00_Metadata), or None."""
    folder = Path(folder)
    if (folder / "00_Metadata").is_dir():
        return folder
    for m in sorted(folder.rglob("00_Metadata")):
        return m.parent
    return None


def _clean_name(folder_name: str) -> str:
    n = re.sub(r"-\d{8}T\d+Z.*$", "", folder_name)          # Google Drive download suffix
    n = re.sub(r"^Project\s*\d+\s*[-:]?\s*", "", n).strip(" -_")
    return n or folder_name


def discover_new_projects(base: Path, data_root: str, claimed: set, taken_ids: set) -> list[dict]:
    """New project folders dropped into Project_Data that config/projects.yaml does not mention.
    Folders in the artifact-blueprint layout are picked up automatically; anything else is reported as unsupported."""
    root = Path(base) / data_root
    out = []
    if not root.is_dir():
        return out
    for child in sorted(root.iterdir()):
        if not child.is_dir() or child.name.startswith((".", "_")) or child.name in claimed:
            continue
        m = re.match(r"Project\s*(\d+)", child.name)
        pid = f"P{int(m.group(1))}" if m and f"P{int(m.group(1))}" not in taken_ids else None
        if pid is None:
            k = max([int(i[1:]) for i in taken_ids if i[1:].isdigit()] + [5]) + 1
            pid = f"P{k}"
        taken_ids.add(pid)
        layout = _layout_root(child)
        name = _clean_name(child.name)
        out.append(dict(id=pid, code=f"AUTO-{pid}", name=name, adapter="blueprint" if layout else None, folder=child.name,
                        path=layout or child, auto=True))
    return out


def load_config():
    cfg = yaml.safe_load(open(ROOT / "config" / "projects.yaml", encoding="utf-8"))
    out, claimed, data_base = [], set(), None
    for p in cfg["projects"]:
        # Project_Data may sit inside the code folder or one level up (RISE/Project_Data next to RISE/RISE_Code)
        hits = []
        for base in (ROOT, ROOT.parent):
            hits = sorted(glob.glob(str(base / cfg["data_root"] / p["folder"])))
            if hits:
                data_base = data_base or base
                break
        p = dict(p)
        p["path"] = Path(hits[0]) if hits else None
        if hits:
            try:
                claimed.add(Path(hits[0]).relative_to((data_base or base) / cfg["data_root"]).parts[0])
            except ValueError:
                pass
        out.append(p)
    if data_base is None:
        data_base = next((b for b in (ROOT, ROOT.parent) if (b / cfg["data_root"]).is_dir()), ROOT)
    out += discover_new_projects(data_base, cfg["data_root"], claimed, {p["id"] for p in out})
    return out


def calibrate_thresholds(series: pd.Series, frac: float = 1 / 3, min_n: int = 3, warn_mult: float = 1.5, crit_mult: float = 2.5):
    """Project-calibrated thresholds for metrics whose scale differs by project and that have no contractual SLA:
    target = median of the project's first third of sprints (non-zero), warning = 1.5x, critical = 2.5x."""
    v = series.dropna()
    v = v[v > 0]
    if len(v) < min_n:
        return None
    k = max(min_n, int(np.ceil(len(series) * frac)))
    base = float(v.iloc[:k].median())
    return (round(base, 2), round(base * warn_mult, 2), round(base * crit_mult, 2))


def milestone_slip_asof(milestones: pd.DataFrame, sprint_ends: pd.Series, base_col: str, actual_col: str) -> pd.Series:
    """Point-in-time schedule variance: for each sprint end, the worst slip over milestones already due.
    Delivered milestones count their real slip; overdue ones count (sprint_end - baseline) so far."""
    m = milestones.copy()
    m[base_col] = pd.to_datetime(m[base_col]); m[actual_col] = pd.to_datetime(m[actual_col])
    out = []
    for e in pd.to_datetime(sprint_ends):
        due = m[m[base_col] <= e]
        slips = []
        for _, r in due.iterrows():
            if pd.notna(r[actual_col]) and r[actual_col] <= e:
                slips.append((r[actual_col] - r[base_col]).days)
            else:
                slips.append((e - r[base_col]).days)
        out.append(max(slips) if slips else 0)
    return pd.Series(out, index=sprint_ends.index if hasattr(sprint_ends, "index") else None, dtype=float).clip(lower=0)
