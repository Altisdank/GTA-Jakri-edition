#!/bin/bash
# V=fl,nf,s TOOL=bil_form.py verktyg/bilvisare/gor.sh s051 ... : builds the cars and draws them without a browser in ut/v.jpg (OUT=other name). Sheet paths in the json are relative to the repo folder.
cd "$(dirname "$0")/../.."; mkdir -p ut
for k in "$@"; do echo "== $k"; [ -n "$NOBUILD" ] || OPENBLAS_NUM_THREADS=1 python3 verktyg/${TOOL:-bil_form.py} verktyg/fordon/$k.json || exit 1; done; python3 verktyg/bilvisare/rit.py ut/${OUT:-v}.jpg ${V:-fl,s,nf,bl,t,nb} "$@"
