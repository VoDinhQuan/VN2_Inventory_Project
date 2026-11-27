"""Local model bundles with categorical schema and immutable metadata."""
from pathlib import Path
import joblib


def save_bundle(path: Path,bundle: dict) -> None:
    """Only save trusted local models; pickle bundles must not be loaded from strangers."""
    path.parent.mkdir(parents=True,exist_ok=True)
    joblib.dump(bundle,path)


def load_bundle(path: Path) -> dict:
    """Load a trusted local bundle."""
    return joblib.load(path)
