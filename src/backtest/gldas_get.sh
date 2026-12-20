#!/bin/bash
u="$1"; s="$2"; o=/home/claude/hc/dl/gldas/$s.nc4
[ -s "$o" ] && exit 0
for i in 1 2 3 4; do
  curl -s -L --netrc-file .secrets/netrc -b /tmp/cj_gldas -o "$o.part" -m 120 "$u" && head -c 4 "$o.part" | grep -q HDF && mv "$o.part" "$o" && exit 0
  sleep $((i*5))
done
echo "FAIL $s" >> /home/claude/hc/dl/gldas_fail.log; rm -f "$o.part"
