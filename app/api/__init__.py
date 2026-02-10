from __future__ import annotations

import pkgutil
from pathlib import Path

# NOTE:
# The FastAPI monolith routers live under `legacy-app/api/`, but some code imports
# them via `app.api.*`. When `app/api/` exists (e.g. in some deployments), Python
# would otherwise stop searching `legacy-app/api/`. We extend the package search
# path so `from app.api import products` continues to resolve correctly.
__path__ = pkgutil.extend_path(__path__, __name__)  # type: ignore[name-defined]

legacy_api_dir = (Path(__file__).resolve().parent.parent.parent / "legacy-app" / "api").resolve()
if legacy_api_dir.exists():
    __path__.append(str(legacy_api_dir))  # type: ignore[attr-defined]

