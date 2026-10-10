"""Knowledge layer (RAG): TF-IDF retrieval over each project's narrative documents, restricted to what was knowable by the
selected sprint so history views never leak hindsight."""
from __future__ import annotations
import re
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer


def sprint_no(sid) -> int | None:
    m = re.search(r"(\d+)", str(sid))
    return int(m.group(1)) if m else None


class KnowledgeBase:
    def __init__(self, docs: list[dict] | pd.DataFrame):
        df = pd.DataFrame(docs).copy()
        if df.empty:
            df = pd.DataFrame(columns=["project_id", "source", "sprint_id", "title", "text"])
        df["sprint_no"] = df.sprint_id.map(sprint_no)
        df["text"] = df.text.astype(str)
        self.df = df.reset_index(drop=True)
        self.vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), min_df=1, sublinear_tf=True)
        self.M = self.vec.fit_transform(self.df.text) if len(self.df) else None

    def search(self, project_id: str, query: str, upto_sprint: int, k: int = 3, min_sim: float = 0.05) -> list[dict]:
        if self.M is None:
            return []
        ok = ((self.df.project_id == project_id) & (self.df.sprint_no.fillna(10 ** 6) <= upto_sprint)).values
        if not ok.any():
            return []
        sims = (self.M @ self.vec.transform([query]).T).toarray().ravel()
        # favour recent documents slightly
        rec = 1 + 0.1 * (self.df.sprint_no.fillna(0).values / max(upto_sprint, 1))
        sims = np.where(ok, sims * rec, -1)
        out = []
        for i in np.argsort(-sims)[:k]:
            if sims[i] < min_sim:
                continue
            r = self.df.iloc[i]
            out.append(dict(source=r.source, sprint_id=r.sprint_id, title=r.title, score=round(float(sims[i]), 3), snippet=_snippet(r.text, query)))
        return out


def _snippet(text: str, query: str, width: int = 320) -> str:
    words = [w for w in re.findall(r"[a-z]{4,}", query.lower())]
    low = text.lower()
    pos = min([low.find(w) for w in words if low.find(w) >= 0] or [0])
    a = max(0, pos - 80)
    s = text[a:a + width].strip()
    return ("..." if a else "") + s + ("..." if a + width < len(text) else "")
