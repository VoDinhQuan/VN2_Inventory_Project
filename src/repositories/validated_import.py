"""Phase11 safe import boundary; legacy importer bytes remain immutable for provenance."""
from pathlib import Path
from ..qa import completed_run,verify_completed,compare_observations,database_metrics
from ..database import database_path,connect
from ..data_loader import VN2DataLoader,to_long
from .importer import import_project as legacy_import,_reconcile
import pandas as pd


def import_project(db_path: Path | str | None=None, *, run_dir: Path | None=None, include_validation: bool=False) -> dict:
    """Validate complete evidence and stored raw values before returning idempotent reuse."""
    run=completed_run(run_dir);verify_completed(run)
    path=database_path(db_path)
    if path.is_file():
        with connect(path,readonly=True) as connection:
            exists=connection.execute("SELECT COUNT(*) FROM sqlite_master WHERE name='ImportBatches'").fetchone()[0]
            if exists and connection.execute('SELECT COUNT(*) FROM ImportBatches').fetchone()[0]:
                loader=VN2DataLoader();history=loader.load_history().long
                test=loader.load_official_test(allow_official_test=True).rename(columns={'simulation_input_demand':'sales'})
                flags=to_long(loader.read('Week 0 - In Stock.csv','in_stock'),'in_stock')
                test=test.merge(flags,on=['Store','Product','date'],validate='one_to_one')
                observed=pd.concat([history,test],ignore_index=True).rename(columns={'Store':'store_id','Product':'product_id','date':'week_start','sales':'units'})
                compare_observations(connection,observed)
                # v1 idempotence checked counts only. Revalidate fact values before reuse.
                options=connection.execute('SELECT options_json FROM ImportBatches').fetchone()
                import json
                stored_validation=json.loads(options[0])['include_validation']
                _reconcile(connection,observed,pd.read_parquet(run/'inventory_paths.parquet'),
                           pd.read_parquet(run/'forecasts.parquet'),pd.read_parquet(run/'quantiles.parquet'),run,stored_validation)
                database_metrics(connection)
    return legacy_import(db_path,run_dir=run,include_validation=include_validation)
