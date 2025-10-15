import numpy as np
from typing import Dict, Optional
from .config import ISPTConfig

class ISPTModel:
    """
    Wrapper that tries to use superpoint_transformer if installed;
    otherwise uses a simple MLP/RandomForest fallback.
    """
    def __init__(self, cfg: ISPTConfig):
        self.cfg = cfg
        self.backend = "fallback"
        self.model = None
        if cfg.use_spt:
            try:
                # Example import path; adjust according to the SPT repo layout
                import superpoint_transformer as spt  # noqa: F401
                self.backend = "spt"
            except Exception as e:
                self.backend = "fallback"
        if self.backend == "fallback":
            # Default: small MLP using sklearn
            from sklearn.neural_network import MLPClassifier
            self.model = MLPClassifier(hidden_layer_sizes=(64,64), max_iter=50)

    def train(self, X: np.ndarray, y: np.ndarray):
        if self.backend == "spt":
            # For a full SPT training, you would construct SPT datasets/graphs and call its Trainer.
            # Here we expose only a stub so the pipeline can run end-to-end.
            raise NotImplementedError("Please use SPT training scripts for full training, or use fallback MLP.")
        else:
            self.model.fit(X, y)

    def predict(self, X: np.ndarray) -> np.ndarray:
        if self.backend == "spt":
            # You can adapt features to SPT's forward pass as needed.
            # This is a placeholder: return zeros (rock) if no SPT model is provided.
            return np.zeros(X.shape[0], dtype=np.int32)
        else:
            return self.model.predict(X).astype(np.int32)

    def predict_proba(self, X: np.ndarray) -> Optional[np.ndarray]:
        if self.backend == "spt":
            return None
        else:
            if hasattr(self.model, "predict_proba"):
                return self.model.predict_proba(X)
            return None
