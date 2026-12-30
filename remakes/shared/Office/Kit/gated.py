"""The gate stands before shaping, baking, painting and exporting, for every model of every kind: realistic-model-remaster/checks/gate.py.
gated.stop(folder) ends the program unless that model has passed it with its list, photos and the checks as they are now."""
import subprocess,sys
from pathlib import Path
GATE=Path(__file__).resolve().parents[5]/'realistic-model-remaster/checks/gate.py' if '__file__' in globals() else None
def stop(d='.'):
 r=subprocess.run(['python','-X','utf8',str(GATE),'--require',str(Path(d).resolve())],capture_output=True,text=True,encoding='utf8',errors='replace')
 if r.returncode:print((r.stdout+r.stderr).strip()[-900:] or 'ERROR: GATE CLOSED: the gate itself did not run',flush=True);sys.exit(3)
