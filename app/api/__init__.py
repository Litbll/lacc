from __future__ import annotations

import pkgutil
from pathlib import Path

       
                                                                                  
                                                                                 
                                                                                
                                                                        
__path__ = pkgutil.extend_path(__path__, __name__)                              

legacy_api_dir = (Path(__file__).resolve().parent.parent.parent / "legacy-app" / "api").resolve()
if legacy_api_dir.exists():
    __path__.append(str(legacy_api_dir))                              

