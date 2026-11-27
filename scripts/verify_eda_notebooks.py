"""Execute both Phase 3 notebooks using this venv and a temporary kernelspec."""
from pathlib import Path
import asyncio
import json
import os
import sys
import tempfile

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    """Persist real cell outputs, with no permanent kernel or dependency changes."""
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    original = os.environ.get("JUPYTER_PATH")
    try:
        with tempfile.TemporaryDirectory(prefix="vn2_eda_kernel_") as directory:
            kernel = Path(directory) / "kernels/vn2_eda"
            kernel.mkdir(parents=True)
            (kernel / "kernel.json").write_text(json.dumps({
                "argv": [sys.executable, "-m", "ipykernel_launcher", "-f", "{connection_file}"],
                "display_name": "VN2 historical EDA", "language": "python"}), encoding="utf-8")
            os.environ["JUPYTER_PATH"] = directory + (os.pathsep + original if original else "")
            for name in ["02_eda.ipynb", "03_stockout_analysis.ipynb"]:
                path = ROOT / "notebooks" / name
                notebook = nbformat.read(path, as_version=4)
                NotebookClient(notebook, timeout=120, kernel_name="vn2_eda",
                               resources={"metadata": {"path": str(ROOT)}}).execute()
                nbformat.validate(notebook)
                nbformat.write(notebook, path)
                print(f"Executed {name}: {sum(c.cell_type == 'code' for c in notebook.cells)} code cells")
    finally:
        if original is None:
            os.environ.pop("JUPYTER_PATH", None)
        else:
            os.environ["JUPYTER_PATH"] = original


if __name__ == "__main__":
    main()
