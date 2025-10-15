import numpy as np
from typing import Dict, Tuple
import os

def _has_ext(path, exts):
    return any(path.lower().endswith(e) for e in exts)

def read_point_cloud(path: str) -> Dict[str, np.ndarray]:
    """
    Read PLY/LAZ/LAS and return a dict with at least keys: xyz [N,3], rgb [N,3] or None, intensity [N,1] or None.
    """
    if _has_ext(path, [".ply"]):
        from plyfile import PlyData
        ply = PlyData.read(path)
        v = ply["vertex"].data
        xyz = np.vstack([v["x"], v["y"], v["z"]]).T.astype(np.float32)
        rgb = None
        for k in ["red", "green", "blue"]:
            if k not in v.dtype.names:
                break
        else:
            rgb = np.vstack([v["red"], v["green"], v["blue"]]).T.astype(np.float32)
            if rgb.max() > 1.0: rgb /= 255.0
        intensity = v["intensity"].astype(np.float32) if "intensity" in v.dtype.names else None
        return {"xyz": xyz, "rgb": rgb, "intensity": intensity}
    elif _has_ext(path, [".las", ".laz"]):
        import laspy
        las = laspy.read(path)
        xyz = np.vstack([las.x, las.y, las.z]).T.astype(np.float32)
        rgb = None
        if hasattr(las, "red") and hasattr(las, "green") and hasattr(las, "blue"):
            rgb = np.vstack([las.red, las.green, las.blue]).T.astype(np.float32)
            if rgb.max() > 1.0: rgb /= 65535.0
        intensity = getattr(las, "intensity", None)
        if intensity is not None:
            intensity = np.asarray(intensity, dtype=np.float32)
        return {"xyz": xyz, "rgb": rgb, "intensity": intensity}
    else:
        raise ValueError(f"Unsupported file format: {os.path.splitext(path)[1]}")

def write_ply_with_labels(path: str, xyz: np.ndarray, rgb: np.ndarray, labels: np.ndarray):
    from plyfile import PlyData, PlyElement
    N = xyz.shape[0]
    if rgb is None:
        rgb = np.zeros((N,3), dtype=np.uint8)
    else:
        arr = rgb.copy()
        if arr.max() <= 1.0: arr = (arr * 255).clip(0,255).astype(np.uint8)
        rgb = arr
    labels = labels.astype(np.int32).reshape(-1,1)
    vert = np.empty(N, dtype=[("x","f4"),("y","f4"),("z","f4"),
                              ("red","u1"),("green","u1"),("blue","u1"),
                              ("label","i4")])
    vert["x"],vert["y"],vert["z"] = xyz[:,0], xyz[:,1], xyz[:,2]
    vert["red"],vert["green"],vert["blue"] = rgb[:,0], rgb[:,1], rgb[:,2]
    vert["label"] = labels[:,0]
    PlyData([PlyElement.describe(vert, "vertex")], text=False).write(path)
