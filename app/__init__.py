from __future__ import annotations

import pkgutil
from pathlib import Path

       
                                                                            
                                                                        
                                                                        
__path__ = pkgutil.extend_path(__path__, __name__)                              

legacy_dir = (Path(__file__).resolve().parent.parent / "legacy-app").resolve()
if legacy_dir.exists():
    __path__.append(str(legacy_dir))                              

