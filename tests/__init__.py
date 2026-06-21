from pathlib import Path
import sys


src_path = Path(__file__).resolve().parents[1] / "src"
if src_path.exists():
    sys.path.insert(0, str(src_path))
