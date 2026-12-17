# How far are the training misses from white noise? Compared with 5000 shuffles of the same misses (shuffling = true white noise).
import contextlib, io
import numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    import white_noise_models_hires as w
rng = np.random.default_rng(0); L = 24
def r(e):
    e = e - e.mean(); return np.array([(e[k:] * e[:-k]).sum() for k in range(1, L + 1)]) / (e**2).sum()
def adj_r2(e, p=15):
    X = np.column_stack([np.ones(len(e) - p)] + [e[p-k:-k] for k in range(1, p + 1)]); y = e[p:]
    res = y - X @ np.linalg.lstsq(X, y, rcond=None)[0]; n = len(y)
    return 1 - (res @ res / (n - p - 1)) / (((y - y.mean())**2).sum() / (n - 1))
for name, (m, _) in w.misses.items():
    e = m.to_numpy(); a = r(e); S = np.array([r(rng.permutation(e)) for _ in range(5000)])
    size = lambda a: np.sqrt((a**2).mean(-1))
    print(f"{name}: typical link {size(a):.3f}, pure noise {size(S).mean():.3f} (95% below {np.quantile(size(S), .95):.3f}); largest {abs(a).max():.2f}, pure noise largest {abs(S).max(1).mean():.2f} (95% below {np.quantile(abs(S).max(1), .95):.2f}); share of variance past 15 misses explain (adjusted) {100*adj_r2(e):.0f}%")
