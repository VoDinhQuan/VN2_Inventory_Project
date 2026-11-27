"""Create the Phase9 SQLite schema without overwriting an existing database."""
from pathlib import Path
import argparse
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.database import initialize


def main() -> None:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--db',type=Path,help='DB path or VN2_DB_PATH; relative to project root')
    args=parser.parse_args()
    print(initialize(args.db))


if __name__=='__main__':
    main()
