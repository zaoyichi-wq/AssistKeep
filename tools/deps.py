"""Resolve only checksum-pinned build inputs. No network when the cache is complete."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import zipfile

def prepare(tmp, cache):
    cache.mkdir(exist_ok=True, parents=True)
    lib=tmp/'lib'
    lib.mkdir()
    for entry in Path('tools/deps.lock').read_text().splitlines():
        digest,name,url=entry.split()
        file=cache/name
        if not file.exists():
            if os.getenv('OFFLINE')=='1':
                raise SystemExit('Missing '+name)
            file=tmp/name
            subprocess.run(['curl','--proto','=https','--proto-redir','=https','-fsSL',
                            '--retry','2',url,'-o',str(file)],check=True)
        if hashlib.sha256(file.read_bytes()).hexdigest()!=digest:
            raise SystemExit('Checksum mismatch for '+name)
        if file.parent==tmp:
            (cache/name).write_bytes(file.read_bytes())
        with zipfile.ZipFile(file) as z:
            (lib/(file.stem+'.jar')).write_bytes(z.read('classes.jar'))
    # The Shizuku service executes exactly the same fixed, reviewable script.
    script=Path('tools/mobile.sh').read_text().replace('# INSERT_RELAY',Path('tools/coloros.sh').read_text().rstrip('\n'))
    script=script.replace('RELAY_SHA256',hashlib.sha256(Path('tools/coloros.sh').read_bytes()).hexdigest())
    (tmp/'MobileScript.java').write_text('package dev.assistkeep.guard; final class MobileScript { static final String BODY='+
                                         json.dumps(script,ensure_ascii=False)+'; }\n',encoding='utf-8')

if __name__=='__main__':
    prepare(Path(sys.argv[1]),Path(sys.argv[2]))
