"""Predictive layer: next-sprint Red probability.

Features per sprint (25): 20 metric shortfalls (0 = on target, 1 = worst) + 5 dimension trends over 3 sprints.
Trend-term gate: the 5 trend terms are kept only if they raise the out-of-fold AUC by more than TREND_GATE over the shortfalls alone.
Model: L2 logistic regression. Displayed history uses leave-one-project-out (LOPO) out-of-fold predictions, so a project is
never scored by a model that saw it. Contribution_i = coef_i * standardised_x_i, so contributions + intercept == logit exactly."""
from __future__ import annotations
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from sklearn.metrics import roc_auc_score

from .schema import DIMENSIONS, load_catalog

C_REG = 0.1             # inverse L2 strength; chosen by leave-one-project-out AUC (0.78 at 0.1 vs 0.75 at 0.03, 0.73 at 10)
TREND_WINDOW = 3
FLAG_AT = 0.25          # probability at which RISE raises an early warning
HIGH_AT, MED_AT = 0.35, 0.15
TREND_GATE = 0.01       # minimum out-of-fold AUC gain for the trend terms to stay in the shipped model


def metric_cols() -> list[str]:
    return load_catalog().metric_id.tolist()


def feature_names() -> list[str]:
    return [f"short__{m}" for m in metric_cols()] + [f"trend__{d}" for d in DIMENSIONS]


def build_features(scored: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Returns (X, imputed_mask) for one project's scored sprint table."""
    cat = load_catalog()
    X, imp = pd.DataFrame(index=scored.index), pd.DataFrame(index=scored.index)
    for d in DIMENSIONS:
        ms = cat[cat.dimension == d].metric_id
        sf = pd.concat([(100 - scored[f"{m}__score"]) / 100 for m in ms], axis=1)
        dim_mean = sf.mean(axis=1)
        for m, col in zip(ms, sf.columns):
            v = sf[col]
            X[f"short__{m}"] = v.fillna(dim_mean)
            imp[f"short__{m}"] = v.isna()
    for d in DIMENSIONS:
        tr = -(scored[f"{d}__score"] - scored[f"{d}__score"].shift(TREND_WINDOW)) / 100     # + = deteriorating
        X[f"trend__{d}"] = tr.fillna(0.0)
        imp[f"trend__{d}"] = tr.isna()
    X = X.fillna(0.0)
    return X[feature_names()], imp[feature_names()]


def build_target(scored: pd.DataFrame) -> pd.Series:
    """y_t = 1 if the NEXT sprint is labelled Red; NaN where unknown (last sprint or unlabeled)."""
    nxt = scored.label_rag.shift(-1)
    return nxt.map({"Red": 1.0, "Amber": 0.0, "Green": 0.0})


def _fit(X: pd.DataFrame, y: pd.Series):
    """L2-penalised logistic regression with coefficients constrained >= 0: more shortfall / deterioration can never lower risk."""
    mu, sd = X.mean(), X.std(ddof=0).replace(0, 1.0)
    Z, t = ((X - mu) / sd).values, y.values.astype(float)
    n, k = Z.shape
    lam = 1.0 / (C_REG * n)

    def f(w):
        b, c = w[0], w[1:]
        z = Z @ c + b
        loss = np.mean(np.logaddexp(0, z) - t * z) + 0.5 * lam * np.sum(c ** 2)
        g = 1 / (1 + np.exp(-z)) - t
        return loss, np.concatenate([[g.mean()], Z.T @ g / n + lam * c])

    r = minimize(f, np.zeros(k + 1), jac=True, method="L-BFGS-B", bounds=[(None, None)] + [(0, None)] * k)
    return dict(mu=mu, sd=sd, coef=pd.Series(r.x[1:], index=X.columns), intercept=float(r.x[0]))


def _predict(model: dict, X: pd.DataFrame) -> tuple[pd.Series, pd.DataFrame]:
    z = (X - model["mu"]) / model["sd"]
    contrib = z * model["coef"]
    logit = contrib.sum(axis=1) + model["intercept"]
    return 1 / (1 + np.exp(-logit)), contrib


def train_and_validate(proj: dict[str, pd.DataFrame]):
    """proj: project_id -> scored sprint table. Returns dict with final model, OOF predictions, contributions and metrics."""
    feats = {pid: build_features(s) for pid, s in proj.items()}
    targets = {pid: build_target(s) for pid, s in proj.items()}

    def stack(pids):
        X = pd.concat([feats[p][0][targets[p].notna()] for p in pids])
        y = pd.concat([targets[p].dropna() for p in pids])
        return X, y

    def lopo(cols):
        oof, contrib, folds = {}, {}, {}
        for held in proj:
            Xtr, ytr = stack([p for p in proj if p != held])
            mdl = _fit(Xtr[cols], ytr)
            p, c = _predict(mdl, feats[held][0][cols])
            oof[held], contrib[held], folds[held] = p, c, mdl
        ys = pd.concat([targets[p] for p in proj]); rs = pd.concat([oof[p] for p in proj])
        return oof, contrib, folds, float(roc_auc_score(ys[ys.notna()], rs[ys.notna()]))

    # trend-term gate: ship the trend terms only if they add more than TREND_GATE out-of-fold AUC
    all_cols = feature_names()
    short_cols = [c for c in all_cols if c.startswith("short__")]
    with_trend, without_trend = lopo(all_cols), lopo(short_cols)
    keep_trend = with_trend[3] - without_trend[3] > TREND_GATE
    cols = all_cols if keep_trend else short_cols
    oof, contrib, folds, _ = with_trend if keep_trend else without_trend
    feats = {pid: (X[cols], imp[cols]) for pid, (X, imp) in feats.items()}
    Xall, yall = stack(list(proj))
    final = _fit(Xall, yall)

    # pooled out-of-fold evaluation
    rows = []
    for pid, s in proj.items():
        d = pd.DataFrame({"project_id": pid, "sprint_no": s.sprint_no, "risk": oof[pid], "y": targets[pid], "health": s.health_score, "label": s.label_rag})
        rows.append(d)
    ev = pd.concat(rows)
    lab = ev.dropna(subset=["y"])
    m = {"n_rows": int(len(lab)), "n_red_next": int(lab.y.sum()), "base_rate": float(lab.y.mean())}
    m["auc_model"] = float(roc_auc_score(lab.y, lab.risk))
    m["auc_with_trend"], m["auc_without_trend"] = with_trend[3], without_trend[3]
    m["trend_gate"] = TREND_GATE
    m["trend_terms_kept"] = bool(keep_trend)
    m["auc_health_score_only"] = float(roc_auc_score(lab.y, -lab.health))
    per = {}
    for pid, g in lab.groupby("project_id"):
        per[pid] = float(roc_auc_score(g.y, g.risk)) if g.y.nunique() == 2 else None
    m["auc_by_project"] = per

    # early-warning backtest: each Red onset (previous sprint not Red); was a flag raised in the sprints before it?
    onsets, leads = 0, []
    for pid, s in proj.items():
        labs, r = s.label_rag.tolist(), oof[pid].tolist()
        for t in range(1, len(labs)):
            if labs[t] == "Red" and labs[t - 1] != "Red":
                onsets += 1
                k = 0
                while t - 1 - k >= 0 and r[t - 1 - k] >= FLAG_AT and k < 6:
                    k += 1
                leads.append(dict(project_id=pid, onset_sprint=int(s.sprint_no.iloc[t]), lead_sprints=k, risk_one_sprint_before=float(r[t - 1])))
    m["onsets"] = onsets
    m["onsets_flagged"] = int(sum(1 for l in leads if l["lead_sprints"] >= 1))
    m["mean_lead_sprints"] = float(np.mean([l["lead_sprints"] for l in leads if l["lead_sprints"] >= 1])) if m["onsets_flagged"] else 0.0
    quiet = lab[lab.label != "Red"]
    m["false_alarm_rate"] = float((quiet.risk >= FLAG_AT).mean()) if len(quiet) else 0.0
    m["flag_threshold"] = FLAG_AT
    return dict(final=final, oof=oof, contrib=contrib, folds=folds, feats=feats, metrics=m, onsets=pd.DataFrame(leads), eval=ev, targets=targets)


def band(p: float) -> str:
    return "High" if p >= HIGH_AT else "Medium" if p >= MED_AT else "Low"


def dimension_risk(scored_by_proj: dict[str, pd.DataFrame], targets: dict[str, pd.Series]):
    """Single-dimension logistic models (dimension shortfall + dimension trend), LOPO. Returns {pid: DataFrame(sprint x dimension)}."""
    out = {pid: pd.DataFrame(index=s.index, columns=DIMENSIONS, dtype=float) for pid, s in scored_by_proj.items()}
    for d in DIMENSIONS:
        F = {}
        for pid, s in scored_by_proj.items():
            sc = s[f"{d}__score"]
            F[pid] = pd.DataFrame({"short": ((100 - sc) / 100), "trend": (-(sc - sc.shift(TREND_WINDOW)) / 100).fillna(0.0)})
        for held in scored_by_proj:
            tr = [p for p in scored_by_proj if p != held]
            X = pd.concat([F[p][targets[p].notna() & F[p].short.notna()] for p in tr]); y = pd.concat([targets[p][targets[p].notna() & F[p].short.notna()] for p in tr])
            if y.nunique() < 2 or len(X) < 10:
                continue
            mdl = _fit(X, y)
            Fh = F[held]; ok = Fh.short.notna()
            if ok.any():
                p, _ = _predict(mdl, Fh[ok])
                out[held].loc[ok, d] = p
    return out
