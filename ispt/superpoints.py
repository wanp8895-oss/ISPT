import numpy as np
from typing import Dict, Tuple, List
from .graph import superpoint_graph

def prelim_superpoints_from_cca(comp_ids: np.ndarray, features: np.ndarray):
    """
    P1 superpoints = connected components labels.
    Return segment id per point and aggregated per-segment features/centroids.
    """
    seg_ids = comp_ids.copy()
    K = seg_ids.max() + 1
    return seg_ids, K

def aggregate_by_segments(seg_ids: np.ndarray, xyz: np.ndarray, feats: np.ndarray):
    K = seg_ids.max() + 1
    centroids = np.zeros((K,3), dtype=np.float32)
    agg = np.zeros((K, feats.shape[1]), dtype=np.float32)
    counts = np.zeros(K, dtype=np.int32)
    for k in range(K):
        m = (seg_ids == k)
        counts[k] = m.sum()
        centroids[k] = xyz[m].mean(0)
        agg[k] = feats[m].mean(0)
    return centroids, agg, counts

def build_hierarchy(seg_ids: np.ndarray, xyz: np.ndarray, feats: np.ndarray, levels: int = 2):
    """
    Simple proxy: iterative coarsening by merging small neighboring segments to reach ~median size.
    Returns: list of (seg_ids_level, centroids_level, features_level, edges_level)
    """
    centroids, agg, counts = aggregate_by_segments(seg_ids, xyz, feats)
    edges = superpoint_graph(centroids, k=16)
    hierarchy = [(seg_ids, centroids, agg, edges)]
    cur_seg = seg_ids.copy()
    cur_cent = centroids; cur_feat = agg; cur_edges = edges
    for L in range(1, levels):
        # Coarsen: greedily merge segments with degree<k/2 or below size threshold
        size_th = np.median(counts)
        parent = np.arange(len(cur_cent))
        # union-find helpers
        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x
        def union(a,b):
            ra, rb = find(a), find(b)
            if ra != rb: parent[rb] = ra
        for (a,b) in cur_edges:
            if counts[a] < size_th or counts[b] < size_th:
                union(a,b)
        # New labels
        uniq = {}
        nid = 0
        for i in range(len(cur_cent)):
            r = find(i)
            if r not in uniq:
                uniq[r] = nid; nid += 1
        K2 = nid
        # Map points
        sp_map = np.array([uniq[find(i)] for i in range(len(cur_cent))], dtype=np.int32)
        seg_ids2 = sp_map[cur_seg]
        cent2, feat2, counts2 = aggregate_by_segments(seg_ids2, xyz, feats)
        edges2 = superpoint_graph(cent2, k=16)
        hierarchy.append((seg_ids2, cent2, feat2, edges2))
        cur_seg, cur_cent, cur_feat, cur_edges, counts = seg_ids2, cent2, feat2, edges2, counts2
    return hierarchy
