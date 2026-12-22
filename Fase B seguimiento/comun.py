"""Rutas y utilidades comunes de la fase B (PROTOCOLO.md)."""
from pathlib import Path
import os, sys

AQUI = Path(__file__).resolve().parent
BPP = AQUI.parent
FASE2 = BPP / "Respuesta revision" / "Fase 2"
TRABAJO = Path("C:/Users/ignac/Documents/Codex/2026-12-11/ne/work")
for ruta in (AQUI, FASE2, BPP / "Brecha 2-3", BPP / "Medicion", BPP / "Prueba Piloto",
             BPP / "Cribado brecha 1", BPP / "Familia 0-1", TRABAJO / "pydeps"):
    if str(ruta) not in sys.path:
        sys.path.insert(0, str(ruta))
WINLIBS = Path(os.environ.get("LOCALAPPDATA", "")) / (
    "Microsoft/WinGet/Packages/BrechtSanders.WinLibs.POSIX.UCRT_Microsoft.Winget.Source_"
    "8wekyb3d8bbwe/mingw64/bin")
if WINLIBS.is_dir() and str(WINLIBS) not in os.environ.get("PATH", ""):
    os.environ["PATH"] = str(WINLIBS) + os.pathsep + os.environ.get("PATH", "")
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
EXE = TRABAJO / "buildplain" / "precpack.exe"
REPO = TRABAJO / "PrecPack"
