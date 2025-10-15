import numpy as np
from typing import Tuple, Dict
from collections import deque

def voxelize(xyz: np.ndarray, voxel: float):
    base = xyz.min(0)
    coords = np.floor((xyz - base) / voxel).astype(np.int32)
    return coords, base

def connected_components_3d(coords: np.ndarray, connectivity: int = 6) -> np.ndarray:
    """
    coords: [N,3] integer voxel coordinates
    Returns: comp_ids [N] with 0..K-1 labels
    """
    # Build map from voxel to point indices
    vox2pts: Dict[Tuple[int,int,int], list] = {}
    for i, c in enumerate(coords):
        key = (int(c[0]), int(c[1]), int(c[2]))
        vox2pts.setdefault(key, []).append(i)
    voxels = list(vox2pts.keys())
    voxel_index = {v:i for i,v in enumerate(voxels)}
    # neighbor offsets
    if connectivity == 6:
        neigh = [(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]
    else:
        neigh = [(dx,dy,dz) for dx in (-1,0,1) for dy in (-1,0,1) for dz in (-1,0,1) if not (dx==dy==dz==0)]
    # adjacency list among voxels
    adj = [[] for _ in voxels]
    S = set(voxels)
    for i, v in enumerate(voxels):
        x,y,z = v
        for dx,dy,dz in neigh:
            nb = (x+dx, y+dy, z+dz)
            if nb in S:
                adj[i].append(voxel_index[nb])
    # BFS components over voxels
    V = len(voxels)
    voxel_comp = -np.ones(V, dtype=np.int32)
    cur = 0
    for i in range(V):
        if voxel_comp[i] != -1: continue
        dq = deque([i])
        voxel_comp[i] = cur
        while dq:
            u = dq.popleft()
            for v in adj[u]:
                if voxel_comp[v] == -1:
                    voxel_comp[v] = cur
                    dq.append(v)
        cur += 1
    # Map back to points
    comp_ids = -np.ones(coords.shape[0], dtype=np.int32)
    for v, idxs in vox2pts.items():
        vi = voxel_index[v]
        comp = voxel_comp[vi]
        comp_ids[np.array(idxs, dtype=int)] = comp
    return comp_ids
