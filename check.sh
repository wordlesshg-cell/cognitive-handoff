#!/usr/bin/env bash
set -euo pipefail
unset PYTHONOPTIMIZE FULL_CONTEXT
export PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1
mkdir -p logs
lean --version | tee logs/version.txt
lean -DwarningAsError=true Continuity.lean | tee logs/lean.txt
test "$(grep -c "^'Continuity\." logs/lean.txt)" = 18
lean -DwarningAsError=true Frontier.lean | tee logs/frontier_lean.txt
test "$(grep -c "^.Frontier[.]" logs/frontier_lean.txt)" = 4
if grep -E 'sorryAx|sorry|admit|^axiom |native_decide' logs/lean.txt logs/frontier_lean.txt Continuity.lean Frontier.lean ; then exit 1 ; fi
python -V >>logs/version.txt
python -c "import scipy, numpy;print('scipy',scipy.__version__);print('numpy',numpy.__version__)" >>logs/version.txt
python audit.py >logs/audit.txt
python round25.py >logs/round25.txt
python round26.py >logs/round26.txt
python controls.py >logs/controls.txt
python frontier.py | tee logs/frontier.txt
python verify_witness.py | tee logs/witness.txt
python stress.py | tee logs/stress.txt
python - <<'PY'
from pathlib import Path
from csv import DictReader
def csv(name):
    with open(name) as f:return list(DictReader(f))
r=csv('migration.csv')
assert len(r)==96 and len(csv('memory.csv'))==129
vals=[float(v['mean_ok']) for v in r if v['bridge']=='0.1']
assert abs(min(vals)-.52552585)<1e-8 and abs(max(vals)-.549855175)<1e-8
log=Path('logs/round26.txt').read_text()
assert '202 0.466515' in log and '0.368287' in log and '0.834534' in log
print('All checks passed.')
PY
