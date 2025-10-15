from dataclasses import dataclass

@dataclass
class CSFParams:
    cloth_resolution: float = 0.5
    class_threshold: float = 0.5
    rigidity: int = 3
    steep_slope_fit: bool = True
    time_step: float = 0.65
    iterations: int = 500

@dataclass
class ISPTConfig:
    # Feature parameters
    voxel_size_density: float = 0.2  # m, for volumetric density estimation
    vdvi_threshold: float = 0.05     # vegetation removal threshold (VDVI > 0.05)
    # CCA parameters
    cca_voxel: float = 0.25          # voxel size (m) for connected components
    cca_connectivity: int = 6        # 6 or 26 (3D)
    # Superpoint graph
    sp_knn: int = 16                 # k for kNN graph among superpoints
    # Model options
    use_spt: bool = False            # try to import and use SPT model
    num_classes: int = 2             # 0=rock, 1=vegetation
    # CSF
    csf: CSFParams = CSFParams()
