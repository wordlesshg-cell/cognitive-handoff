#!/usr/bin/env bash
# Optional, slower check with unpooled 12-state pairs.
set -euo pipefail
unset PYTHONOPTIMIZE
cd "$(dirname "$0")"
mkdir -p full_context
(
  cd full_context
  OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 FULL_CONTEXT=1 python ../frontier.py | tee results.txt
  python ../verify_witness.py
)
python - <<'PY'
from csv import DictReader
def read(p):
    with open(p) as f: return list(DictReader(f))
x=read('frontier.csv')
y=read('full_context/frontier.csv')
assert len(x)==len(y)==9
print('Largest frontier difference across the two encodings')
gap=max(abs(float(a[k])-float(b[k])) for a,b in zip(x,y) for k in a)
print(gap)
assert gap<1e-12
PY
