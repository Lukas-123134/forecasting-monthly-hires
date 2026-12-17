# Checks of kalman_hires.py: against statsmodels, and for use of future months.
import numpy as np
import statsmodels.api as sm
import kalman_hires as k
for name, (r, u) in k.fits.items():
    a, b, Q, R = k.unpack(r.x); y = k.Y[k.train].to_numpy(); n = len(y)
    m = sm.tsa.statespace.MLEModel(y, k_states=1, k_posdef=1)
    m["design", 0, 0] = 1; m["transition", 0, 0] = a; m["selection", 0, 0] = 1; m["state_cov", 0, 0] = Q; m["obs_cov", 0, 0] = R
    c = u[:n] @ b                                       # statsmodels adds the push for the NEXT month
    m.ssm["state_intercept"] = np.r_[c[1:], 0][None, :]
    m.ssm.initialize_known(np.array([c[0]]), np.array([[a*a*k.y_var + Q]]))
    res = m.ssm.filter()
    assert abs(res.llf_obs.sum() + r.fun) < 1e-6, (res.llf_obs.sum(), -r.fun)
    full = k.Y.to_numpy(); f = k.kalman(full, u, a, b, Q, R)[0]; t = 200
    y2 = full.copy(); y2[t:] += 50; u2 = u.copy(); u2[t+1:] += 5
    g = k.kalman(y2, u2, a, b, Q, R)[0]
    assert np.allclose(f[:t+1], g[:t+1]) and not np.isclose(f[t+1], g[t+1])
    print("passed:", name)
