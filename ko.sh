# bash ko.sh file "test args" ... : one after the other
cd "$(dirname "$0")"; o=$1; shift; : > $o; for j in "$@"; do set -- $j; f=$1; shift; s=$SECONDS; echo "### $j" >> $o; KOD="${KOD:-$(cat ../kod.txt 2>/dev/null)}" timeout 170 node $PWD/$f.js "$@" 2>&1 | cut -c1-420 | tail -9 >> $o; echo "($((SECONDS-s)) s)" >> $o; done; echo KLAR >> $o
