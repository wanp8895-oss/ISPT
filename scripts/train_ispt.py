import argparse, os
import numpy as np
from glob import glob
from ispt.config import ISPTConfig
from ispt.data_io import read_point_cloud
from ispt.features import compute_vdvi, volumetric_density, compute_geometric_features, stack_features
from ispt.filters import ground_filter_csf, vegetation_filter_vdvi
from ispt.cca import voxelize, connected_components_3d
from ispt.superpoints import prelim_superpoints_from_cca, build_hierarchy, aggregate_by_segments
from ispt.model_infer import ISPTModel

def discover_files(data_dir):
    exts = (".ply",".las",".laz")
    files = []
    for e in exts:
        files += glob(os.path.join(data_dir, f"*{e}"))
    return files

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True, help="Directory containing labeled point clouds (PLY with 'label' prop)")
    ap.add_argument("--epochs", type=int, default=50)
    ap.add_argument("--use-spt", action="store_true")
    args = ap.parse_args()

    cfg = ISPTConfig(use_spt=args.use_spt)
    files = discover_files(args.data)
    X_all, y_all = [], []
    for f in files:
        dat = read_point_cloud(f)
        xyz, rgb = dat["xyz"], dat["rgb"]
        # Labels
        from plyfile import PlyData
        ply = PlyData.read(f)
        lab = None
        if "label" in ply["vertex"].data.dtype.names:
            lab = np.asarray(ply["vertex"].data["label"]).astype(np.int32)
        if lab is None: 
            continue

        vdvi = compute_vdvi(rgb)
        dens = volumetric_density(xyz, voxel=cfg.voxel_size_density)
        geom = compute_geometric_features(xyz, rgb, dat["intensity"])
        base = {"vdvi": vdvi, "density": dens}
        X = stack_features(geom, base)

        # Optionally filter / segment but we'll train on raw point-wise features here
        mask = np.ones(xyz.shape[0], dtype=bool)
        X_all.append(X[mask])
        y_all.append(lab[mask])

    X_all = np.vstack(X_all); y_all = np.hstack(y_all)
    model = ISPTModel(cfg)
    model.train(X_all, y_all)
    # Save via joblib
    try:
        import joblib, os
        os.makedirs("checkpoints", exist_ok=True)
        joblib.dump(model, "checkpoints/ispt_fallback_model.joblib")
        print("Saved model to checkpoints/ispt_fallback_model.joblib")
    except Exception as e:
        print("Warning: could not save model:", e)

if __name__ == "__main__":
    main()
