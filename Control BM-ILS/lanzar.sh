#!/bin/bash
# Verifica huellas, corre la evaluacion y la analiza. Reanudable con el mismo comando.
set -euo pipefail
cd "$(dirname "$0")"; export PYTHONIOENCODING=utf-8
# DLL de WinLibs antes que las de Git Bash (si no, precpack.exe falla con 0xC0000139)
export PATH="$(cygpath "$LOCALAPPDATA")/Microsoft/WinGet/Packages/BrechtSanders.WinLibs.POSIX.UCRT_Microsoft.Winget.Source_8wekyb3d8bbwe/mingw64/bin:$PATH"
sha256sum -c --quiet huellas.txt
if tasklist | grep -iq precpack; then echo "PrecPack ya esta en ejecucion"; exit 1; fi
date; python evaluar.py --lista "../Expulsion integrada/lista.csv" --work corridas --results resultados.csv --cores 0 2 4 6 > registro.log 2>&1
tail -1 registro.log; date
python -I analizar.py "../Expulsion integrada/lista.csv" "../Expulsion integrada/resultados.csv" resultados.csv informe.md
