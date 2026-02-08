from __future__ import annotations

import pkgutil
from pathlib import Path

# NOTE:
# This repo keeps the FastAPI monolith under `legacy-app/`, but many modules
# still import via `app.*`. We expose `legacy-app/` as part of the `app`
# package search path so imports like `app.api.orders` continue to work.
__path__ = pkgutil.extend_path(__path__, __name__)  # type: ignore[name-defined]

legacy_dir = (Path(__file__).resolve().parent.parent / "legacy-app").resolve()
if legacy_dir.exists():
    __path__.append(str(legacy_dir))  # type: ignore[attr-defined]

