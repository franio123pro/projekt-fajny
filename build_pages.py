"""Build the standalone tour and stage only its HTML for GitHub Pages."""
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
subprocess.run([sys.executable, str(root / "projekt3/build.py")], check=True)
page = (root / "Krzyzowice-3.html").read_bytes()
for marker in (b"WebGLRenderer", b"const maps=", b"data:image/jpeg;base64,", b"</html>"):
    if marker not in page:
        raise ValueError(f"Brak elementu strony {marker!r}")
out = root / "dist"
out.mkdir(exist_ok=True)
(out / "index.html").write_bytes(page)
print(f"dist/index.html ({len(page)} B)")
