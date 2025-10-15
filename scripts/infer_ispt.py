import argparse
import numpy as np
from ispt.config import ISPTConfig
from ispt.data_io import read_point_cloud, write_ply_with_labels
from ispt.features import compute_vdvi, volumetric_density, compute_geometric_features, stack_features
from ispt.filters import ground_filter_csf, vegetation_filter_vdvi
from ispt.cca import voxelize, connected_components_3d
from ispt.superpoints import prelim_superpoints_from_cca, build_hierarchy, aggregate_by_segments
from ispt.graph import superpoint_graph
from ispt.model_infer import ISPTModel

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", required=True, help="Input point cloud (.ply/.las/.laz)")
    ap.add_argument("--out", dest="outp", required=True, help="Output PLY with labels")
    ap.add_argument("--use-spt", action="store_true", help="Force using superpoint_transformer backend (if installed)")
    ap.add_argument("--vdvi-th", type=float, default=None, help="VDVI threshold override")
    ap.add_argument("--cca-voxel", type=float, default=None, help="CCA voxel size override (m)")
    args = ap.parse_args()

    cfg = ISPTConfig()
    if args.vdvi_th is not None:
        cfg.vdvi_threshold = args.vdvi_th
    if args.cca_voxel is not None:
        cfg.cca_voxel = args.cca_voxel
    if args.use_spt:
        cfg.use_spt = True

    data = read_point_cloud(args.inp)
    xyz = data["xyz"]
    rgb = data["rgb"]
    intensity = data["intensity"]

    # === Feature augmentation (VDVI + volumetric density + geometric) ===
    vdvi = compute_vdvi(rgb)
    dens = volumetric_density(xyz, voxel=cfg.voxel_size_density)
    geom = compute_geometric_features(xyz, rgb, intensity)
    base = {"vdvi": vdvi, "density": dens}
    X = stack_features(geom, base)

    # === Hierarchical filtering (CSF ground + VDVI vegetation) ===
    is_ground = ground_filter_csf(xyz, cfg)
    is_veg = vegetation_filter_vdvi(vdvi, threshold=cfg.vdvi_threshold)
    # Keep non-vegetation + non-ground for rock/veg discrimination baseline; or keep all and label later
    keep_mask = ~is_veg  # we can keep ground too for completeness
    xyz_k = xyz[keep_mask]
    rgb_k = rgb[keep_mask] if rgb is not None else None
    X_k = X[keep_mask]

    # === Connected components (P1 superpoints) ===
    coords, base = voxelize(xyz_k, voxel=cfg.cca_voxel)
    comp_ids = connected_components_3d(coords, connectivity=cfg.cca_connectivity)
    seg_ids, K = prelim_superpoints_from_cca(comp_ids, X_k)

    # === Hierarchy and SP graph (simple proxy) ===
    hierarchy = build_hierarchy(seg_ids, xyz_k, X_k, levels=2)
    # Use P1 features (fine level) for classification
    seg_ids1, cent1, feat1, edges1 = hierarchy[0]

    # === Model ===
    # Fallback model is untrained; we'll do a weak heuristic: vegetation if vdvi>th else rock.
    # If you have labels and want to train, use train_ispt.py.
    labels_pts = np.zeros(xyz_k.shape[0], dtype=np.int32)
    vdvi_k = vdvi[keep_mask] if vdvi is not None else None
    if vdvi_k is not None:
        labels_pts = (vdvi_k > cfg.vdvi_threshold).astype(np.int32)

    # Map back to original points (filtered points got labels; others 0)
    labels_all = np.zeros(xyz.shape[0], dtype=np.int32)
    labels_all[keep_mask] = labels_pts

    # Save
    write_ply_with_labels(args.outp, xyz, rgb, labels_all)

if __name__ == "__main__":
    main()
