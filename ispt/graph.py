import numpy as np
from sklearn.neighbors import NearestNeighbors

def superpoint_graph(centroids: np.ndarray, k: int = 16):
    nbrs = NearestNeighbors(n_neighbors=min(k, len(centroids))).fit(centroids)
    idx = nbrs.kneighbors(return_distance=False)
    # Build undirected edges (i->j where i<j) without duplicates
    edges = set()
    for i, row in enumerate(idx):
        for j in row:
            if i == j: continue
            a,b = (i,j) if i<j else (j,i)
            edges.add((a,b))
    edges = np.array(sorted(list(edges)), dtype=np.int32)
    return edges
