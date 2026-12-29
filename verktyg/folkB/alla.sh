#!/bin/bash
# alla.sh <work folder> [names]: builds the figures into <work>/out and draws them. Needs <work>/work/<name>/front.png ... from klipp.py (see folkB.md)
K=$(cd "$(dirname "$0")" && pwd); export ARB=$(realpath $1); shift; cd $ARB; mkdir -p out; [ -f ras.so ] || gcc -O3 -shared -fPIC -o ras.so $K/ras.c -lm
for n in ${@:-kofta dunjacka lopare kappa bud huva}; do (cd $K; python3 folk_form.py $n.py $ARB/work/$n && python3 folk_bild.py $n.py $ARB/work/$n $ARB/out) && python3 $K/se.py $n && python3 $K/zoom.py $n && python3 $K/orto.py $n 0 320 1.5 front left back; done
