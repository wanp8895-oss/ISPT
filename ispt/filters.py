import numpy as np
from typing import Tuple
from .config import ISPTConfig

def ground_filter_csf(xyz: np.ndarray, cfg: ISPTConfig) -> np.ndarray:
    """
    Returns a boolean mask 'is_ground' with True for ground points.
    Tries CSF first, falls back to plane-fitting.
    """
    try:
        from CSF import CSF
        csf = CSF.CSF()
        csf.params.bSloopSmooth = cfg.csf.steep_slope_fit
        csf.params.clothResolution = cfg.csf.cloth_resolution
        csf.params.class_threshold = cfg.csf.class_threshold
        csf.params.rigidness = cfg.csf.rigidity
        csf.params.time_step = cfg.csf.time_step
        csf.params.iterations = cfg.csf.iterations
        # CSF expects lists
        csf.setPointCloud(xyz.astype(np.float32).tolist())
        ground = CSF.VecInt()
        non_ground = CSF.VecInt()
        csf.do_filtering(ground, non_ground)
        mask = np.zeros(xyz.shape[0], dtype=bool)
        mask[np.array(list(ground), dtype=int)] = True
        return mask
    except Exception:
        # Fallback: robust plane (RANSAC)
        from sklearn.linear_model import RANSACRegressor
        X = xyz[:, :2]
        y = xyz[:, 2]
        model = RANSACRegressor(min_samples=0.2, residual_threshold=0.15, max_trials=100)
        model.fit(X, y)
        y_pred = model.predict(X)
        resid = np.abs(y - y_pred)
        return resid < 0.2

def vegetation_filter_vdvi(vdvi: np.ndarray, threshold: float) -> np.ndarray:
    """
    Returns boolean mask 'is_vegetation' where VDVI > threshold.
    """
    if vdvi is None:
        return np.zeros(0, dtype=bool)
    return (vdvi > threshold)
