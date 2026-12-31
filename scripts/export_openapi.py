"""Deterministically export the FastAPI OpenAPI schema to openapi.json."""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
BACKEND_SRC = REPO_ROOT / "backend" / "src"
if str(BACKEND_SRC) not in sys.path:
    sys.path.insert(0, str(BACKEND_SRC))

from ai_factory.api.app import create_app  # noqa: E402
from ai_factory.config import Settings  # noqa: E402


def render_openapi_json() -> str:
    """Build the FastAPI app with a disposable workspace path and serialize OpenAPI JSON."""
    with tempfile.TemporaryDirectory(prefix="ai-factory-openapi-") as tmp_dir:
        settings = Settings(_env_file=None, WORKSPACES_DIR=Path(tmp_dir))
        app = create_app(settings=settings)
        schema = app.openapi()
    return json.dumps(schema, indent=2, sort_keys=True) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Export FastAPI OpenAPI schema to openapi.json")
    parser.add_argument(
        "--output",
        type=Path,
        default=REPO_ROOT / "openapi.json",
        help="Destination path for the OpenAPI JSON snapshot (default: <repo>/openapi.json)",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Exit with non-zero status if the committed openapi.json is out of date.",
    )
    args = parser.parse_args()

    rendered = render_openapi_json()
    output_path: Path = args.output

    if args.check:
        if not output_path.exists():
            print(f"ERROR: {output_path} does not exist. Run scripts/export_openapi.py first.")
            return 1
        current = output_path.read_text(encoding="utf-8")
        if current != rendered:
            print(
                f"ERROR: {output_path} is out of date. "
                "Run `cd backend && uv run python ../scripts/export_openapi.py`."
            )
            return 1
        print(f"OK: {output_path} matches FastAPI OpenAPI schema.")
        return 0

    output_path.write_text(rendered, encoding="utf-8")
    print(f"Wrote OpenAPI schema to {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
