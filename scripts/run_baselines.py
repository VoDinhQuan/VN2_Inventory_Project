"""Run the predeclared Phase5 protocol on audited historical data only."""
from pathlib import Path
import sys,json
from datetime import datetime
from zoneinfo import ZoneInfo
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import yaml
from src.config import ROOT
from src.eda import load_verified_history
from src.data_audit import sha256,reference_hashes
from src.backtesting import rolling_predictions,inventory_validation
from src.metrics import grouped_metrics


def main() -> None:
    """Save OOF, grouped metrics, simulated trajectories and provenance."""
    data,provenance=load_verified_history(); before=reference_hashes()
    config_path=ROOT/'configs/backtesting.yaml'; config=yaml.safe_load(config_path.read_text())
    output=ROOT/'results/baselines'; output.mkdir(parents=True,exist_ok=True)
    predictions=rolling_predictions(data,config)
    predictions.to_parquet(output/'oof_predictions.parquet',index=False)
    for name,groups in [('overall',['model']),('horizon',['model','horizon']),('store',['model','horizon','Store']),
                         ('product',['model','horizon','Product']),('pattern',['model','horizon','demand_pattern']),
                         ('origin',['model','forecast_origin'])]:
        grouped_metrics(predictions,groups).to_csv(output/f'metrics_{name}.csv',index=False)
    inventory,paths=inventory_validation(data,config,sorted(predictions.model.unique()))
    inventory.to_csv(output/'inventory_comparison.csv',index=False)
    paths.to_parquet(output/'inventory_paths.parquet',index=False)
    summary={'run_time':datetime.now(ZoneInfo('Asia/Saigon')).isoformat(),'input':provenance,'config':config,
             'protocol_sha256':sha256(ROOT/'docs/EXPERIMENT_PROTOCOL.md'),'config_sha256':sha256(config_path),
             'origins':predictions.forecast_origin.nunique(),'prediction_rows':len(predictions),
             'first_origin':str(predictions.forecast_origin.min()),'last_origin':str(predictions.forecast_origin.max()),
             'first_target':str(predictions.target_week.min()),'last_target':str(predictions.target_week.max()),
             'all_zero_training_series_origins':len(predictions.loc[predictions.all_zero_train,['Store','Product','forecast_origin']].drop_duplicates()),
             'nonnegative_predictions':bool(predictions.prediction.ge(0).all()),'reference_unchanged':reference_hashes()==before,
             'code_hashes':{f'src/{n}.py':sha256(ROOT/f'src/{n}.py') for n in ['baselines','backtesting','metrics']}}
    (output/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(grouped_metrics(predictions,['model']).sort_values('MAE').to_string(index=False))
    print(inventory.sort_values('total_cost').to_string(index=False))
    print(json.dumps(summary,ensure_ascii=False,indent=2))


if __name__=='__main__': main()
