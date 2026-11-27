"""Import verified observations and completed experiment results; never reruns a model."""
from pathlib import Path
import argparse
import json
import logging
import time
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.config import ROOT
from src.repositories.validated_import import import_project


def main() -> None:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--db',type=Path)
    parser.add_argument('--run-dir',type=Path,help='Completed official run; default latest.json')
    parser.add_argument('--include-validation',action='store_true',help='Import real Phase5/6 OOF and rolling model registry')
    parser.add_argument('--report',type=Path,default=ROOT/'reports/database/import_validation.json')
    args=parser.parse_args()
    logging.basicConfig(level=logging.INFO,format='%(levelname)s %(message)s')
    started=time.perf_counter()
    audit=import_project(args.db,run_dir=args.run_dir,include_validation=args.include_validation)
    audit['cli_runtime_seconds']=time.perf_counter()-started
    args.report.parent.mkdir(parents=True,exist_ok=True)
    args.report.write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(audit,ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
