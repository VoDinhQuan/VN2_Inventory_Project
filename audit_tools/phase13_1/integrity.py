"""Read-only verification of old snapshots, manifests and original finding sources."""
from pathlib import Path
import zipfile
from .contracts import read_json, relative_path, require, sha256
from .inventory import verify_inventory

MUTABLE = {'PROJECT_STATUS.md','CHANGELOG.md'}


def verify_legacy(root: Path) -> dict:
    """Old accepted artifacts remain authoritative bytes, not writable templates."""
    baseline=read_json(root/'reports/phase13/baseline_snapshot.json')
    changed=[p for p,v in baseline['files'].items() if not (root/p).is_file() or sha256(root/p)!=v['sha256']]
    require(set(changed)<=MUTABLE, 'V1 baseline bytes changed')
    backup=relative_path(root,baseline['backup']['path'])
    require(sha256(backup)==baseline['backup']['sha256'],'V1 backup digest mismatch')
    with zipfile.ZipFile(backup) as archive:
        require(set(archive.namelist())==set(baseline['files']),'Backup members mismatch')
        require(archive.testzip() is None,'Backup CRC failure')
    old=read_json(root/'reports/phase13/artifact_manifest.json')
    verified=0
    for p,item in old['files'].items():
        require(sha256(relative_path(root,p))==item['sha256'],'Phase13 artifact changed: '+p);verified+=1
    for p,digest in old['documents'].items():
        require(sha256(relative_path(root,p))==digest,'Phase13 document changed: '+p);verified+=1
    review=read_json(root/'reports/independent_review/phase13/review_manifest.json')
    skipped=[]
    for p,digest in review['files'].items():
        if p in MUTABLE:
            skipped.append(p);continue
        require(sha256(relative_path(root,p))==digest,'Initial Independent Review changed: '+p);verified+=1
    return {'status':'passed','baseline':{'status':'passed','files':len(baseline['files']),'allowed_document_changes':changed},
            'legacy_manifests':{'status':'passed','hashes_verified':verified,'mutable_root_docs_excluded':skipped},
            'backup':{'sha256':sha256(backup),'crc':'passed','members':len(baseline['files'])}}


def verify_all(root: Path, checkpoint: dict) -> dict:
    legacy=verify_legacy(root)
    current=verify_inventory(root,checkpoint['files'],MUTABLE)
    require(current['status']=='passed','Protected inventory drift: '+str({k:current[k] for k in ['removed','unexpected_added','unexpected_changed']}))
    import subprocess
    freeze=subprocess.check_output(['git','rev-parse','v1-freeze-20261201'],cwd=root,text=True).strip()
    require(freeze==checkpoint['freeze'],'V1 tag moved')
    return {'status':'passed','before_after':current, **{k:v for k,v in legacy.items() if k!='status'},
            'freeze_tag':{'status':'passed','commit':freeze}}
