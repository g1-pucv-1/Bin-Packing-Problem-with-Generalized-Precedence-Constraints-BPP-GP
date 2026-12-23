#!/bin/bash
# Corre toda la replica en serie; se detiene ante cualquier error. Reanudable.
set -euo pipefail
cd "$(dirname "$0")"; export PYTHONIOENCODING=utf-8
W=C:/Users/ignac/Documents/Codex/2026-12-11/ne/work; I=$W/replica_desfases
export PATH="$(cygpath "$LOCALAPPDATA")/Microsoft/WinGet/Packages/BrechtSanders.WinLibs.POSIX.UCRT_Microsoft.Winget.Source_8wekyb3d8bbwe/mingw64/bin:$PATH"
sha256sum -c --quiet huellas.txt
if tasklist | grep -iq precpack; then echo "PrecPack ya esta en ejecucion"; exit 1; fi
python -I generar.py "$(cat huella_instancias.txt)"
date; python -I "../Cribado brecha 1/cribar_brecha.py" --repo $I --lista lista_cribado.csv --work corridas_cribado --results cribado.csv --cores 0 2 4 6 > registro_cribado.log 2>&1
tail -1 registro_cribado.log; tail -1 registro_cribado.log | grep -q "fallas: 0"
python -I seleccionar.py cribado.csv lista.csv
date; python -I evaluar.py $I --lista lista.csv --work corridas --results resultados.csv --cores 0 2 4 6 > registro.log 2>&1
tail -1 registro.log; date
python -I analizar.py lista.csv resultados.csv informe.md
