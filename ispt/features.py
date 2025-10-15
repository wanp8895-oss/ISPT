import numpy as np
from typing import Dict, Tuple

def compute_vdvi(rgb: np.ndarray) -> np.ndarray:
    """
    Visible-band Difference Vegetation Index (VDVI)
    VDVI = (2*G - R - B) / (2*G + R + B), safe-div with eps
    """
    if rgb is None: 
        return None
    R, G, B = rgb[:,0], rgb[:,1], rgb[:,2]
    num = (2.0*G - R - B)
    den = (2.0*G + R + B) + 1e-6
    return (num / den).astype(np.float32)

def volumetric_density(xyz: np.ndarray, voxel: float) -> np.ndarray:
    """
    Points-per-voxel estimate mapped back to points.
    """
    coords = np.floor((xyz - xyz.min(0)) / voxel).astype(np.int32)
    # Hash voxel coords
    keys = coords[:,0].astype(np.int64)*73856093 ^ coords[:,1].astype(np.int64)*19349663 ^ coords[:,2].astype(np.int64)*83492791
    unique, counts = np.unique(keys, return_counts=True)
    # Map back
    key_to_count = dict(zip(unique, counts))
    dens = np.array([key_to_count[k] for k in keys], dtype=np.float32) / float(voxel**3)
    return dens

def compute_geometric_features(xyz: np.ndarray, rgb: np.ndarray=None, intensity: np.ndarray=None) -> Dict[str, np.ndarray]:
    """
    Uses the 'point_geometric_features' library if available.
    Falls back to simple PCA-based features otherwise.
    """
    try:
        from point_geometric_features import features as pgf
        feats = pgf.compute_all_features(xyz)  # API may differ; adjust if needed
        # Ensure some standard keys exist
        out = {}
        for k in ["linearity","planarity","scattering","verticality","curvature","elevation"]:
            if k in feats: out[k] = feats[k].astype(np.float32)
        if "elevation" not in out:
            out["elevation"] = (xyz[:,2] - xyz[:,2].min()).astype(np.float32)
        return out
    except Exception:
        # Fallback: local PCA in kNN neighborhood
        from sklearn.neighbors import NearestNeighbors
        nbrs = NearestNeighbors(n_neighbors=16).fit(xyz)
        idx = nbrs.kneighbors(return_distance=False)
        N = xyz.shape[0]
        linearity = np.zeros(N, dtype=np.float32)
        planarity = np.zeros(N, dtype=np.float32)
        scattering = np.zeros(N, dtype=np.float32)
        verticality = np.zeros(N, dtype=np.float32)
        curvature = np.zeros(N, dtype=np.float32)
        elevation = (xyz[:,2] - xyz[:,2].min()).astype(np.float32)
        z_axis = np.array([0,0,1.0])
        for i in range(N):
            P = xyz[idx[i]]
            C = P.mean(0)
            Q = P - C
            cov = (Q.T @ Q) / (Q.shape[0]-1 + 1e-6)
            w, v = np.linalg.eigh(cov)  # ascending
            l1, l2, l3 = w[2], w[1], w[0] + 1e-9
            linearity[i] = (l1 - l2) / (l1 + 1e-9)
            planarity[i] = (l2 - l3) / (l1 + 1e-9)
            scattering[i] = (l3) / (l1 + 1e-9)
            n = v[:,0]  # smallest eigenvalue -> normal
            verticality[i] = 1.0 - np.abs(n @ z_axis)
            curvature[i] = (l3) / (l1 + l2 + l3 + 1e-9)
        return {"linearity":linearity, "planarity":planarity, "scattering":scattering,
                "verticality":verticality, "curvature":curvature, "elevation":elevation}

def stack_features(base: Dict[str, np.ndarray], extras: Dict[str, np.ndarray]) -> np.ndarray:
    feats = []
    for d in (base, extras):
        for k,v in d.items():
            if v is None: continue
            v = np.asarray(v).reshape(-1,1) if v.ndim == 1 else v
            feats.append(v.astype(np.float32))
    return np.hstack(feats)
