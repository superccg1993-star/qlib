import numpy as np

def rolling_slope(a, window):
    n = len(a)
    result = np.full(n, np.nan)
    x = np.arange(window, dtype=float)
    xm = x.mean()
    xv = ((x - xm) ** 2).sum()
    for i in range(window - 1, n):
        y = a[i - window + 1 : i + 1]
        mask = ~np.isnan(y)
        if mask.sum() >= 2:
            yv = y[mask]
            xv2 = x[mask]
            slope = ((xv2 - xm) * (yv - yv.mean())).sum() / xv
            result[i] = slope
    return result

def rolling_rsquare(a, window):
    n = len(a)
    result = np.full(n, np.nan)
    x = np.arange(window, dtype=float)
    xm = x.mean()
    xv = ((x - xm) ** 2).sum()
    for i in range(window - 1, n):
        y = a[i - window + 1 : i + 1]
        mask = ~np.isnan(y)
        if mask.sum() >= 2:
            yv = y[mask]
            xv2 = x[mask]
            ym = yv.mean()
            dx = xv2 - xm
            dy = yv - ym
            ss_xy = (dx * dy).sum()
            ss_xx = (dx ** 2).sum()
            ss_yy = (dy ** 2).sum()
            if ss_xx > 0 and ss_yy > 0:
                r = ss_xy / np.sqrt(ss_xx * ss_yy)
                result[i] = r * r
    return result

def rolling_resi(a, window):
    n = len(a)
    result = np.full(n, np.nan)
    x = np.arange(window, dtype=float)
    xm = x.mean()
    xv = ((x - xm) ** 2).sum()
    for i in range(window - 1, n):
        y = a[i - window + 1 : i + 1]
        mask = ~np.isnan(y)
        if mask.sum() >= 2:
            yv = y[mask]
            xv2 = x[mask]
            ym = yv.mean()
            dx = xv2 - xm
            dy = yv - ym
            slope = (dx * dy).sum() / xv
            intercept = ym - slope * xm
            result[i] = y[-1] - (slope * (window - 1) + intercept)
    return result

def expanding_slope(a):
    n = len(a)
    result = np.full(n, np.nan)
    for i in range(1, n):
        y = a[: i + 1]
        mask = ~np.isnan(y)
        if mask.sum() >= 2:
            yv = y[mask]
            xv = np.where(mask)[0].astype(float)
            xm = xv.mean()
            ym = yv.mean()
            dx = xv - xm
            dy = yv - ym
            ss_xy = (dx * dy).sum()
            ss_xx = (dx ** 2).sum()
            if ss_xx > 0:
                result[i] = ss_xy / ss_xx
    return result

def expanding_rsquare(a):
    n = len(a)
    result = np.full(n, np.nan)
    for i in range(1, n):
        y = a[: i + 1]
        mask = ~np.isnan(y)
        if mask.sum() >= 2:
            yv = y[mask]
            xv = np.where(mask)[0].astype(float)
            xm = xv.mean()
            ym = yv.mean()
            dx = xv - xm
            dy = yv - ym
            ss_xy = (dx * dy).sum()
            ss_xx = (dx ** 2).sum()
            ss_yy = (dy ** 2).sum()
            if ss_xx > 0 and ss_yy > 0:
                r = ss_xy / np.sqrt(ss_xx * ss_yy)
                result[i] = r * r
    return result

def expanding_resi(a):
    n = len(a)
    result = np.full(n, np.nan)
    for i in range(1, n):
        y = a[: i + 1]
        mask = ~np.isnan(y)
        if mask.sum() >= 2:
            yv = y[mask]
            xv = np.where(mask)[0].astype(float)
            xm = xv.mean()
            ym = yv.mean()
            dx = xv - xm
            dy = yv - ym
            ss_xy = (dx * dy).sum()
            ss_xx = (dx ** 2).sum()
            if ss_xx > 0:
                slope = ss_xy / ss_xx
                intercept = ym - slope * xm
                result[i] = y[i] - (slope * i + intercept)
    return result
