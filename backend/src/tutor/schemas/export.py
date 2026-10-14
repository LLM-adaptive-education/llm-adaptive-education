"""Pydantic modellerinden JSON Schema dosyalarını üretir.

Kullanım: `uv run python -m tutor.schemas.export <çıktı_klasörü>` (bkz. `make schemas`).
"""

import json
import sys
from pathlib import Path

from tutor.config import REPO_ROOT

from . import EXPORTED


def main() -> None:
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else REPO_ROOT / "shared" / "json-schema"
    out.mkdir(parents=True, exist_ok=True)
    for name, model in EXPORTED.items():
        schema = model.model_json_schema(mode="serialization")
        path = out / f"{name}.schema.json"
        path.write_text(json.dumps(schema, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"yazıldı: {path.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
