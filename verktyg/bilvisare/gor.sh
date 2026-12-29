#!/bin/bash
cd /tmp/claude-0/s/470882287284/scratchpad/w/bil3; sed -i 's#"\.\./delad#"../../delad#' verktyg/fordon/s0*.json
for k in "$@"; do echo "== $k"; OPENBLAS_NUM_THREADS=1 python3 verktyg/bil_form.py verktyg/fordon/$k.json || exit 1; done; cd ../../b3; python3 rit.py v.jpg ${V:-fl,s,nf,bl,t,nb} "$@"
