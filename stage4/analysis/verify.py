"""Read distributed files, then test a temporary isolated copy using standard Python."""
import hashlib, shutil, subprocess, sys, tempfile
from pathlib import Path
root=Path(__file__).resolve().parents[1]
lines=(root/'SHA256SUMS.txt').read_text().splitlines()
for line in lines:
    checksum,rel=line.split('  ',1)
    if hashlib.sha256((root/rel).read_bytes()).hexdigest()!=checksum:
        raise ValueError('Checksum failed for '+rel)
print(len(lines),'extension checksums passed',flush=True)
with tempfile.TemporaryDirectory() as d:
    copy=Path(d)/'check'
    for folder in ['analysis','inputs']:
        shutil.copytree(root/folder,copy/folder)
    subprocess.run([sys.executable,str(copy/'analysis/calculate.py')],check=True)
    for name in ['impact','peer_bridge','acceptance','sensitivity']:
        path='data/'+name+'.csv'
        if (root/path).read_bytes()!=(copy/path).read_bytes():
            raise ValueError('Rebuild differs for '+name)
print('4/4 generated tables agree byte for byte')
