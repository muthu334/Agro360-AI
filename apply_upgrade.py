"""Upgrade existing v4 installation without modifying databases, artifacts or venv."""
from pathlib import Path
import shutil, socket, datetime, sys
SOURCE=Path(__file__).resolve().parent
DEST=Path.home()/'Downloads'/'Agro360_AI_Source'/'Agro360-AI'
FILES=['app.py','engine.py','decision.py','inference.py','benchmark.py','static/index.html','static/app.js','static/v4.js','static/v5.js','tests/test_v5.py','export_maize_onnx.py','README.md','SNAPDRAGON.md','TEST_RESULTS_V5.md','requirements-onnx.txt','.gitignore','evidence/README.md','evidence/erode_maize_kharif.csv','evidence/tamil_nadu_mandi_2026-12-15.csv','evidence/price_metrics.webp','evidence/price_placement.webp','evidence/maize_metrics.webp','evidence/maize_placement.webp']
def apply(source=SOURCE,dest=DEST,check_ports=True):
 if not (dest/'engine.py').is_file() or not (dest/'.venv/Scripts/python.exe').is_file() or not (dest/'static/v4.js').is_file():raise RuntimeError(f'Existing v4 installation not found: {dest}')
 if check_ports:
  for port in (8766,8767):
   with socket.socket() as s:
    s.settimeout(.5)
    if s.connect_ex(('127.0.0.1',port))==0:raise RuntimeError(f'Port {port} is in use. Stop the Agro360 server (Ctrl+C) before upgrading.')
 if any(not (source/f).is_file() for f in FILES):raise RuntimeError('Upgrade incomplete. Extract the entire ZIP first.')
 backup=dest.parent/('Agro360-v4-backup-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f'));backup.mkdir()
 originals={f for f in FILES if (dest/f).is_file()}
 for f in sorted(originals):
  (backup/f).parent.mkdir(parents=True,exist_ok=True);shutil.copy2(dest/f,backup/f)
 for f in (dest/'data').glob('*.sqlite3*'):
  (backup/'data').mkdir(exist_ok=True);shutil.copy2(f,backup/'data'/f.name)
 attempted=[]
 try:
  for f in FILES:
   attempted.append(f);(dest/f).parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source/f,dest/f)
 except Exception:
  for f in attempted:
   if f in originals:shutil.copy2(backup/f,dest/f)
   else:(dest/f).unlink(missing_ok=True)
  raise
 return backup
if __name__=='__main__':
 try:
  backup=apply();print('Agro360 AI v5.0 upgrade complete. Existing data, artifacts and .venv preserved.');print('Code and database backup:',backup);print('Launch from original project folder: .venv\\Scripts\\python.exe app.py --open')
 except Exception as e:print('Upgrade stopped:',e);sys.exit(1)
