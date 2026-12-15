from __future__ import annotations

import base64
from pathlib import Path
import tarfile
import tempfile


ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "kaggle" / "cheezie_wan22.py"
OUTPUT = ROOT / "kaggle" / "cheezie_wan22_bundled.py"


def main() -> int:
    with tempfile.NamedTemporaryFile(suffix=".tar.gz") as temp:
        with tarfile.open(temp.name, "w:gz") as archive:
            for path in [ROOT / "cheezie_ultra", ROOT / "config", ROOT / "assets" / "cheezie_product.png"]:
                archive.add(path, arcname=path.relative_to(ROOT))
        payload = base64.b64encode(Path(temp.name).read_bytes()).decode("ascii")
    source = TEMPLATE.read_text(encoding="utf-8")
    source = source.replace('BUNDLE_BASE64 = ""', f'BUNDLE_BASE64 = "{payload}"')
    OUTPUT.write_text(source, encoding="utf-8")
    print(OUTPUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
