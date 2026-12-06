"""Estatistica dos artigos: GLMM logistico (intercepto aleatorio por persona) por maxima verossimilhanca com
quadratura de Gauss-Hermite adaptativa (mesmo criterio do lme4::glmer com nAGQ>1), GEE, bootstrap por persona,
TOST, Holm, kappa, Spearman."""
import math
import warnings

import numpy as np
import pandas as pd
from scipy import optimize, sparse, stats
from scipy.special import expit, logsumexp

SQ2 = math.sqrt(2.0)


# ---------------------------------------------------------------- GLMM (AGHQ)
class GLMM:
    """y ~ X b + u_persona, u ~ N(0, s^2). Ajuste por ML com AGHQ (nagq nos)."""

    def __init__(self, y, X, grupos, nomes, nagq=25):
        self.y = np.asarray(y, float)
        self.X = np.asarray(X, float)
        g, self.niveis_grupo = pd.factorize(pd.Series(grupos))
        self.g = g
        self.G = len(self.niveis_grupo)
        self.N = len(self.y)
        self.nomes = list(nomes)
        self.Z = sparse.csr_matrix((np.ones(self.N), (g, np.arange(self.N))), shape=(self.G, self.N))
        self.xk, self.wk = np.polynomial.hermite.hermgauss(nagq)
        self.nagq = nagq

    def _modos(self, eta, s2):
        b = np.zeros(self.G)
        for _ in range(100):
            p = expit(eta + b[self.g])
            g1 = self.Z @ (self.y - p) - b / s2
            h2 = -(self.Z @ (p * (1 - p))) - 1 / s2
            passo = g1 / h2
            b = b - passo
            if np.max(np.abs(passo)) < 1e-10:
                break
        p = expit(eta + b[self.g])
        h2 = -(self.Z @ (p * (1 - p))) - 1 / s2
        return b, 1 / np.sqrt(-h2)

    def loglik(self, theta):
        beta, logs = theta[:-1], theta[-1]
        s2 = math.exp(2 * logs)
        eta = self.X @ beta
        b, sd = self._modos(eta, s2)
        bk = b[:, None] + SQ2 * sd[:, None] * self.xk[None, :]  # G x K
        lin = eta[:, None] + bk[self.g]  # N x K
        ll = self.y[:, None] * lin - np.logaddexp(0, lin)
        LL = self.Z @ ll  # G x K
        termo = (LL - bk ** 2 / (2 * s2) - 0.5 * math.log(2 * math.pi * s2) + self.xk[None, :] ** 2
                 + np.log(self.wk)[None, :] + np.log(SQ2 * sd)[:, None])
        return float(np.sum(logsumexp(termo, axis=1)))

    def fit(self):
        import statsmodels.api as sm
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            try:
                b0 = sm.GLM(self.y, self.X, family=sm.families.Binomial()).fit().params
                b0 = np.clip(b0, -8, 8)
            except Exception:
                b0 = np.zeros(self.X.shape[1])
        th0 = np.r_[b0, 0.0]
        f = lambda th: -self.loglik(th)
        res = optimize.minimize(f, th0, method="BFGS", options=dict(gtol=1e-6, maxiter=2000))
        res2 = res
        if not res.success:
            res2 = optimize.minimize(f, res.x, method="Powell", options=dict(xtol=1e-8, ftol=1e-10, maxiter=20000))
        th = res2.x if res2.fun < res.fun else res.x
        self.theta = th
        self.beta = th[:-1]
        self.sigma = math.exp(th[-1])
        self.ll = -min(res.fun, res2.fun)
        k = len(self.beta)
        fronteira = self.sigma < 1e-3
        if fronteira:
            H = _hess(lambda bb: -self.loglik(np.r_[bb, th[-1]]), self.beta)
            V = _inv(H)
        else:
            H = _hess(f, th)
            V = _inv(H)[:k, :k]
        self.cov = V
        self.se = np.sqrt(np.clip(np.diag(V), 0, None))
        self.convergiu = bool(res.success or res2.success)
        self.alerta = []
        if fronteira:
            self.alerta.append("variancia da persona na fronteira (sigma~0)")
        if np.any(np.abs(self.beta) > 12) or np.any(~np.isfinite(self.se)) or np.any(self.se > 25):
            self.alerta.append("possivel separacao (coeficiente ou EP muito grande)")
        if not self.convergiu:
            self.alerta.append("otimizador nao reportou convergencia")
        self.confiavel = not any("separacao" in a for a in self.alerta) and np.all(np.isfinite(self.se))
        return self

    @property
    def icc(self):
        s2 = self.sigma ** 2
        return s2 / (s2 + math.pi ** 2 / 3)

    def contraste(self, c):
        c = np.asarray(c, float)
        est = float(c @ self.beta)
        se = float(math.sqrt(max(c @ self.cov @ c, 0)))
        z = est / se if se > 0 else float("nan")
        p = 2 * stats.norm.sf(abs(z)) if se > 0 else float("nan")
        return dict(log_or=est, se=se, z=z, p=p, OR=math.exp(est), OR_lo=math.exp(est - 1.959964 * se),
                    OR_hi=math.exp(est + 1.959964 * se))

    def wald(self, C):
        C = np.atleast_2d(np.asarray(C, float))
        e = C @ self.beta
        V = C @ self.cov @ C.T
        w = float(e @ np.linalg.solve(V, e))
        return dict(chi2=w, gl=C.shape[0], p=float(stats.chi2.sf(w, C.shape[0])))


def _inv(H):
    try:
        return np.linalg.inv(H)
    except np.linalg.LinAlgError:
        return np.linalg.pinv(H)


def _hess(f, x, h=1e-4):
    x = np.asarray(x, float)
    n = len(x)
    H = np.zeros((n, n))
    for i in range(n):
        for j in range(i, n):
            ei = np.zeros(n); ej = np.zeros(n)
            ei[i] = h; ej[j] = h
            v = (f(x + ei + ej) - f(x + ei - ej) - f(x - ei + ej) + f(x - ei - ej)) / (4 * h * h)
            H[i, j] = H[j, i] = v
    return H


def matriz_celulas(df, col, niveis):
    """Parametrizacao de medias de celula: uma coluna por nivel, sem intercepto."""
    X = np.column_stack([(df[col].values == n).astype(float) for n in niveis])
    return X


def glmm_celulas(df, col, niveis, ycol="y", nagq=25):
    d = df[df[col].isin(niveis) & df[ycol].notna()]
    X = matriz_celulas(d, col, niveis)
    m = GLMM(d[ycol].astype(float).values, X, d["persona"].values, niveis, nagq=nagq).fit()
    return m


def vetor(niveis, mais, menos=()):
    c = np.zeros(len(niveis))
    for n in ([mais] if isinstance(mais, str) else mais):
        c[niveis.index(n)] += 1.0 / (1 if isinstance(mais, str) else len(mais))
    for n in ([menos] if isinstance(menos, str) else menos):
        c[niveis.index(n)] -= 1.0 / (1 if isinstance(menos, str) else len(menos))
    return c


# ---------------------------------------------------------------- GEE e Bayes (sensibilidade)
def gee_celulas(df, col, niveis, ycol="y"):
    import statsmodels.api as sm
    d = df[df[col].isin(niveis) & df[ycol].notna()].sort_values("persona")
    X = matriz_celulas(d, col, niveis)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        m = sm.GEE(d[ycol].astype(float).values, X, groups=pd.factorize(d["persona"])[0],
                   family=sm.families.Binomial(), cov_struct=sm.cov_struct.Exchangeable()).fit()
    return m


def gee_contraste(m, c):
    c = np.asarray(c, float)
    est = float(c @ m.params)
    se = float(math.sqrt(c @ m.cov_params() @ c))
    p = 2 * stats.norm.sf(abs(est / se)) if se > 0 else float("nan")
    return dict(log_or=est, se=se, p=p, OR=math.exp(est))


def bayes_celulas(df, col, niveis, ycol="y"):
    """BinomialBayesMixedGLM (Bayes variacional). Contrastes com variancia somada (aproximacao de campo medio)."""
    from statsmodels.genmod.bayes_mixed_glm import BinomialBayesMixedGLM
    d = df[df[col].isin(niveis) & df[ycol].notna()]
    X = matriz_celulas(d, col, niveis)
    gi = pd.factorize(d["persona"])[0]
    Z = np.zeros((len(d), gi.max() + 1))
    Z[np.arange(len(d)), gi] = 1
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        m = BinomialBayesMixedGLM(d[ycol].astype(float).values, X, Z, np.zeros(Z.shape[1], int)).fit_vb()
    return m


def bayes_contraste(m, c):
    c = np.asarray(c, float)
    k = len(c)
    est = float(c @ m.fe_mean[:k])
    sd = float(math.sqrt(np.sum((c * m.fe_sd[:k]) ** 2)))
    return dict(log_or=est, sd=sd, lo=est - 1.959964 * sd, hi=est + 1.959964 * sd)


# ---------------------------------------------------------------- bootstrap por persona
class Boot:
    """Pesos multinomiais de reamostragem de personas (com as 3 repeticoes de cada uma, pareado entre configs)."""

    def __init__(self, personas, B=10000, seed=20261205):
        self.personas = list(personas)
        self.idx = {p: i for i, p in enumerate(self.personas)}
        P = len(self.personas)
        rng = np.random.default_rng(seed)
        self.B = B
        self.ii = rng.integers(0, P, size=(B, P))  # sorteios em forma de indice (estatisticas nao lineares)
        self.W = np.zeros((B, P))
        np.add.at(self.W, (np.repeat(np.arange(B), P), self.ii.ravel()), 1.0)

    def somas(self, df, valor, filtro=None):
        """Retorna (soma, n) por persona do valor (ignorando NaN)."""
        d = df if filtro is None else df[filtro]
        d = d[d[valor].notna()]
        s = np.zeros(len(self.personas)); n = np.zeros(len(self.personas))
        for p, v in zip(d["persona"], d[valor].astype(float)):
            i = self.idx[p]
            s[i] += v; n[i] += 1
        return s, n

    def media(self, s, n):
        with np.errstate(invalid="ignore", divide="ignore"):
            return (self.W @ s) / (self.W @ n)

    def mediana_conv(self, df, valor):
        """Mediana por conversa reamostrando personas: matriz persona x repeticoes."""
        d = df[df[valor].notna()]
        porp = [d.loc[d["persona"] == p, valor].astype(float).values for p in self.personas]
        L = max([len(v) for v in porp] + [1])
        M = np.full((len(self.personas), L), np.nan)
        for i, v in enumerate(porp):
            M[i, :len(v)] = v
        R = M[self.ii].reshape(self.B, -1)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            return np.nanmedian(R, axis=1)


def ic(dist, nivel=0.95):
    d = np.asarray(dist)
    d = d[np.isfinite(d)]
    if len(d) == 0:
        return (float("nan"), float("nan"))
    a = (1 - nivel) / 2
    return (float(np.quantile(d, a)), float(np.quantile(d, 1 - a)))


def p_boot_bicaudal(dist, nulo=0.0):
    d = np.asarray(dist); d = d[np.isfinite(d)]
    if len(d) == 0:
        return float("nan")
    p = 2 * min(np.mean(d <= nulo), np.mean(d >= nulo))
    return float(min(1.0, max(p, 1.0 / len(d))))


def tost_boot(dist, margem):
    """TOST percentil: p de cada teste unilateral e p_TOST = max. Equivalencia a 5% <=> IC 90% dentro da margem."""
    d = np.asarray(dist); d = d[np.isfinite(d)]
    if len(d) == 0:
        nan = float("nan")
        return dict(p_inf=nan, p_sup=nan, p=nan, ic90=(nan, nan), equivalente_ic90=False, menor_margem=nan)
    p_inf = float(max(np.mean(d <= -margem), 1.0 / len(d)))  # H0: dif <= -margem
    p_sup = float(max(np.mean(d >= margem), 1.0 / len(d)))   # H0: dif >= +margem
    lo, hi = ic(d, 0.90)
    return dict(p_inf=p_inf, p_sup=p_sup, p=max(p_inf, p_sup), ic90=(lo, hi),
                equivalente_ic90=bool(lo > -margem and hi < margem), menor_margem=float(max(abs(lo), abs(hi))))


# ---------------------------------------------------------------- multiplicidade
def holm(ps):
    """Holm sobre os p finitos; p ausente (NaN) continua NaN e nao conta no m."""
    ps = np.asarray(ps, float)
    adj = np.full(len(ps), np.nan)
    fin = np.where(np.isfinite(ps))[0]
    m = len(fin)
    corr = 0.0
    for r, i in enumerate(fin[np.argsort(ps[fin])]):
        corr = max(corr, min(1.0, (m - r) * ps[i]))
        adj[i] = corr
    return adj


# ---------------------------------------------------------------- concordancia
def kappa(a, b):
    a = np.asarray(a, int); b = np.asarray(b, int)
    n = len(a)
    if n == 0:
        return float("nan")
    po = np.mean(a == b)
    pa, pb = a.mean(), b.mean()
    pe = pa * pb + (1 - pa) * (1 - pb)
    return float((po - pe) / (1 - pe)) if pe < 1 else float("nan")


def kappa_pesos(a, b, k=5):
    """Kappa ponderado quadratico para escalas 1..k."""
    a = np.asarray(a, int) - 1; b = np.asarray(b, int) - 1
    if len(a) == 0:
        return float("nan")
    O = np.zeros((k, k))
    np.add.at(O, (a, b), 1)
    O /= O.sum()
    E = np.outer(O.sum(1), O.sum(0))
    i, j = np.indices((k, k))
    Wt = (i - j) ** 2 / (k - 1) ** 2
    den = (Wt * E).sum()
    return float(1 - (Wt * O).sum() / den) if den > 0 else float("nan")


def spearman(a, b):
    a = np.asarray(a, float); b = np.asarray(b, float)
    if len(a) < 3 or np.std(a) == 0 or np.std(b) == 0:
        return float("nan")
    return float(stats.spearmanr(a, b).statistic)


def boot_pares(grupos, f, a, b, B=10000, seed=7):
    """IC de uma estatistica de concordancia f(a, b) reamostrando personas (grupos) com todas as suas linhas."""
    grupos = np.asarray(grupos)
    u, gi = np.unique(grupos, return_inverse=True)
    linhas = [np.where(gi == k)[0] for k in range(len(u))]
    rng = np.random.default_rng(seed)
    a = np.asarray(a); b = np.asarray(b)
    out = np.empty(B)
    for t in range(B):
        sel = rng.integers(0, len(u), len(u))
        ix = np.concatenate([linhas[s] for s in sel])
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            out[t] = f(a[ix], b[ix])
    return ic(out)


def mde(ep, alfa=0.05, poder=0.80):
    return float((stats.norm.ppf(1 - alfa / 2) + stats.norm.ppf(poder)) * ep)


def pareto(pontos):
    """pontos: dict nome -> (custo, beneficio); retorna nomes nao dominados (menor custo, maior beneficio)."""
    out = []
    for n, (c, v) in pontos.items():
        if not (np.isfinite(c) and np.isfinite(v)):
            continue
        dom = any((c2 <= c and v2 >= v and (c2 < c or v2 > v)) for m, (c2, v2) in pontos.items()
                  if m != n and np.isfinite(c2) and np.isfinite(v2))
        if not dom:
            out.append(n)
    return out
