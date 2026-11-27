"""Execute the audit notebook with this interpreter and a temporary kernel spec."""
from pathlib import Path
import json
import os
import sys
import tempfile

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    """Save actual executed notebook outputs; no permanent kernel installation."""
    notebook_path = ROOT / "notebooks/01_data_audit.ipynb"
    notebook = nbformat.read(notebook_path, as_version=4)
    original = os.environ.get("JUPYTER_PATH")
    try:
        with tempfile.TemporaryDirectory(prefix="vn2_kernel_") as directory:
            kernel = Path(directory) / "kernels/vn2_phase1"
            kernel.mkdir(parents=True)
            (kernel / "kernel.json").write_text(json.dumps({
                "argv": [sys.executable, "-m", "ipykernel_launcher", "-f", "{connection_file}"],
                "display_name": "VN2 Phase 1 verification", "language": "python"}), encoding="utf-8")
            os.environ["JUPYTER_PATH"] = directory + (os.pathsep + original if original else "")
            NotebookClient(notebook, timeout=120, kernel_name="vn2_phase1",
                           resources={"metadata": {"path": str(ROOT)}}).execute()
            nbformat.validate(notebook)
            nbformat.write(notebook, notebook_path)
            print(f"Executed {sum(c.cell_type == 'code' for c in notebook.cells)} cells successfully")
    finally:
        if original is None:
            os.environ.pop("JUPYTER_PATH", None)
        else:
            os.environ["JUPYTER_PATH"] = original


if __name__ == "__main__":
    main()
