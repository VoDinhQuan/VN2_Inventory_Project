"""Capture V1 bytes and a local backup before Phase13 documentation; never mutate V1 inputs."""
from __future__ import annotations
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import hashlib
import json
import logging
import os
import platform
import subprocess
import time
import zipfile

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'reports/phase13'
DOMAINS=['src','scripts','configs','tests','dashboard','database','docs','notebooks','reference','results','models','data','reports']
EXCLUDE={'__pycache__','.ipynb_checkpoints','.pytest_cache','.mypy_cache'}
ROOT_FILES=['AGENTS.md','README.md','PROJECT_STATUS.md','CHANGELOG.md','pyproject.toml','.gitignore']


def digest(path: Path) -> str:
    """SHA-256 in chunks, avoiding full database allocation."""
    h=hashlib.sha256()
    with path.open('rb') as handle:
        for block in iter(lambda:handle.read(1024*1024),b''):h.update(block)
    return h.hexdigest()


def git(*args: str) -> str:
    return subprocess.check_output(['git',*args],cwd=ROOT,text=True,encoding='utf-8').strip()


def inventory() -> dict[str,dict]:
    """V1 working bytes, including ignored artifacts, excluding environments and audit outputs."""
    result={}
    for domain in DOMAINS:
        for base,dirs,names in os.walk(ROOT/domain):
            dirs[:]=[d for d in dirs if d not in EXCLUDE and not (Path(base)/d).is_symlink()
                     and not (Path(base)/d).relative_to(ROOT).as_posix().startswith(('reports/phase13','reports/qa/clean_env','reports/qa/work','reports/qa/wheelhouse'))]
            for name in names:
                p=Path(base)/name
                if p.is_symlink():continue
                rel=p.relative_to(ROOT).as_posix()
                if rel.startswith('reports/phase13/'):continue
                result[rel]={'sha256':digest(p),'bytes':p.stat().st_size,'domain':domain}
    for p in [*(ROOT/name for name in ROOT_FILES),*ROOT.glob('requirements*.txt')]:
        result[p.relative_to(ROOT).as_posix()]={'sha256':digest(p),'bytes':p.stat().st_size,'domain':'root'}
    return result


def main() -> None:
    logging.basicConfig(level=logging.INFO,format='%(message)s')
    OUT.mkdir(parents=True,exist_ok=True)
    manifest=OUT/'baseline_snapshot.json'
    if manifest.exists():raise FileExistsError('Never overwrite the V1 baseline snapshot')
    start=time.perf_counter();files=inventory()
    tracked=set(subprocess.check_output(['git','ls-files','-z'],cwd=ROOT).decode('utf-8').split('\0'))
    for relative,entry in files.items():entry['git_tracked']=relative in tracked
    hardware_code="@{cpu=(Get-CimInstance Win32_Processor | Select-Object Name,NumberOfCores,NumberOfLogicalProcessors);os=(Get-CimInstance Win32_OperatingSystem | Select-Object Caption,TotalVisibleMemorySize,FreePhysicalMemory);disks=(Get-PSDrive -PSProvider FileSystem | Select-Object Name,Used,Free)} | ConvertTo-Json -Depth 4 -Compress"
    hardware=json.loads(subprocess.check_output(['powershell','-NoProfile','-Command',hardware_code],text=True,encoding='utf-8'))
    backup=OUT/'v1_working_assets_snapshot.zip'
    with zipfile.ZipFile(backup,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=1,allowZip64=True) as archive:
        for number,(relative,entry) in enumerate(files.items(),1):
            archive.write(ROOT/relative,relative)
            if number%300==0:logging.info('Snapshot: %s/%s files',number,len(files))
    with zipfile.ZipFile(backup) as archive:
        if archive.testzip() is not None:raise ValueError('Snapshot CRC failed')
    changed=[rel for rel,entry in files.items() if digest(ROOT/rel)!=entry['sha256']]
    if changed:raise ValueError('V1 changed during snapshot: '+str(changed))
    result={'captured_at':datetime.now(ZoneInfo('Asia/Saigon')).isoformat(),'v1_commit':git('rev-parse','HEAD'),
        'original_branch':'main','v2_branch':git('branch','--show-current'),'freeze_ref':'v1-freeze-20261201',
        'git_status_at_capture':git('status','--porcelain=v1','--untracked-files=normal'),'python':platform.python_version(),
        'hardware':hardware,'files':files,'file_count':len(files),'total_uncompressed_bytes':sum(x['bytes'] for x in files.values()),
        'backup':{'path':backup.relative_to(ROOT).as_posix(),'bytes':backup.stat().st_size,'sha256':digest(backup),'zip_crc_verified':True},
        'excluded':['.git','.venv','caches','reports/qa/clean_env','reports/qa/work','reports/qa/wheelhouse','reports/phase13'],
        'status':'captured','seconds':time.perf_counter()-start,
        'scope':'Working bytes of V1 code, raw/processed data, models, results, DB and evidence; local backup only, no remote upload'}
    manifest.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    logging.info('Captured %s files; archive %.1f MiB; %.2fs',len(files),backup.stat().st_size/2**20,result['seconds'])


if __name__=='__main__':main()
