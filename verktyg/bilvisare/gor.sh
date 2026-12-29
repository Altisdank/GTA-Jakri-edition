#!/bin/bash
# gor.sh s043 s044 ... : builds the cars and draws them in ut/v.jpg without a browser. V = views, T = the tool, UT = where to draw
cd "$(dirname "$0")/../.."; export OPENBLAS_NUM_THREADS=1; mkdir -p ut
for k in "$@"; do echo "== $k"; python3 ${T:-verktyg/bil_form.py} verktyg/fordon/$k.json || exit 1; done; python3 verktyg/bilvisare/rit.py ${UT:-ut}/v.jpg ${V:-fl,s,nf,bl,t,nb} "$@"
