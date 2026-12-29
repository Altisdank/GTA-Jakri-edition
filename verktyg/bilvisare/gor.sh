#!/bin/bash
# V=fl,nb gor.sh s027 s028 : builds the cars (from the folder of the repo, sheets in $ARK) and draws ut/v.jpg without a browser. T= another tool (bil_form_b.py)
cd "$(dirname "$0")/../.."; mkdir -p ut; export ARK=${ARK:-../../ark/v3} OPENBLAS_NUM_THREADS=1
for k in "$@"; do echo "== $k"; python3 verktyg/${T:-bil_form.py} verktyg/fordon/$k.json || exit 1; done; python3 verktyg/bilvisare/rit.py ${OUT:-ut/v.jpg} ${V:-fl,s,nf,bl,t,nb} "$@"
