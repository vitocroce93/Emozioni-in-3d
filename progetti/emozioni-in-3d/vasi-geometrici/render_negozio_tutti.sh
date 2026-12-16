#!/bin/bash
# Tutte le foto dei vasi per il negozio: rendering/negozio/<oggetto>_<stile>[_pianta].png
cd "$(dirname "$0")"
declare -A COL=([origami]="#A9C3B0" [spirale]="#E8B4B8" [stella]="#9FB7D1" [cristallo]="#C9B6D9" [origami_spirale]="#F2C48D" [onda]="#D08E6E" [nido]="#E9D8A6" [cuore]="#E8B4B8")
STILI="origami spirale stella cristallo origami_spirale onda nido"
job() { blender -b -P render_negozio.py -- rendering/negozio/$1.png parti/$2.stl tre_quarti 0 $3 96 $4 "$5" > /dev/null 2>&1; }
for k in $STILI cuore; do job vaso_$k vaso_$k 1.0 - "${COL[$k]}" & done; wait
for k in $STILI; do job portapenne_$k portapenne_$k 0.85 - "${COL[$k]}" & job portacandela_$k portacandela_$k 0.62 - "${COL[$k]}" & done; wait
for k in $STILI; do job fioriera_$k fioriera_$k 0.8 - "${COL[$k]}" & job fioriera_${k}_pianta fioriera_$k 0.8 fioriera "${COL[$k]}" & done; wait
for k in $STILI; do job mini_$k mini_$k 0.55 - "${COL[$k]}" & done; wait
for k in $STILI; do job fioriera_mini_$k fioriera_mini_$k 0.6 - "${COL[$k]}" & job fioriera_mini_${k}_pianta fioriera_mini_$k 0.6 fioriera_mini "${COL[$k]}" & done; wait
