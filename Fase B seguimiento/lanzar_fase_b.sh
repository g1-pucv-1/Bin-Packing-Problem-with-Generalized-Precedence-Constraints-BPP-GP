#!/usr/bin/env bash
# Coordinador de la fase B (PROTOCOLO.md, sección Comandos). Corre todo en serie.
set -e
cd "$(dirname "$0")"
echo "INICIO $(date)" > registro_fase_b.log
python -I b1_global.py --work corridas_b1 --results resultados_b1.csv --cores 0 2 4 6 > registro_b1.log 2>&1
echo "B1 FIN $(date)" >> registro_fase_b.log
python -I ejecutar_b3.py cribado --work corridas_b3_cribado --results cribado_b3.csv --cores 0 2 4 6 > registro_b3_cribado.log 2>&1
python -I ejecutar_b3.py seleccion --cribado cribado_b3.csv --lista lista_b3.csv >> registro_b3_cribado.log 2>&1
echo "B3 cribado FIN $(date)" >> registro_fase_b.log
python -I ejecutar_b3.py evaluacion --lista lista_b3.csv --work corridas_b3 --results resultados_b3.csv --cores 0 2 4 6 > registro_b3.log 2>&1
echo "B3 FIN $(date)" >> registro_fase_b.log
for s in 2 3; do for ev in brecha1 brecha23; do
  python -I ejecutar_b2.py --semilla $s --evaluacion $ev --work corridas_b2_s${s}_${ev} --results resultados_b2_s${s}_${ev}.csv --cores 0 2 4 6 > registro_b2_s${s}_${ev}.log 2>&1
  echo "B2 s$s $ev FIN $(date)" >> registro_fase_b.log
done; done
python -I analizar_fase_b.py > registro_analisis.log 2>&1
echo "FIN $(date)" >> registro_fase_b.log
