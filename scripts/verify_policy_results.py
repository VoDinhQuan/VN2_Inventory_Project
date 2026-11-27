"""Independent result integrity checks without rerunning Official Test."""
from pathlib import Path
import sys,json
import numpy as np
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.config import ROOT,KEYS
from src.data_audit import reference_hashes,sha256


def main() -> None:
    """Check conservation, shared uncontrollable weeks and complete decision traces."""
    p=ROOT/'results/policy_validation'; s=json.loads((p/'summary.json').read_text())
    audit=json.loads((ROOT/'reports/data_audit/summary.json').read_text())
    assert reference_hashes()==audit['reference_hashes']
    assert sha256(ROOT/'docs/PHASE7_PROTOCOL.md')==s['protocol_sha256']
    assert all(sha256(ROOT/k)==v for k,v in s['code_hashes'].items())
    assert sha256(p/'selected_before_evaluation.json')==s['selected_hash_before']
    paths=pd.read_parquet(p/'inventory_paths.parquet'); orders=pd.read_parquet(p/'order_explanations.parquet')
    assert len(paths)==28*20*599 and len(orders)==28*18*599
    assert paths.groupby(['scope','candidate_id','history_index']).size().eq(599).all()
    assert paths['End Inventory'].ge(0).all() and paths.Orders.ge(0).all()
    assert (paths['Start Inventory']-paths.Sales).eq(paths['End Inventory']).all()
    demand=paths.assign(demand=paths.Sales+paths['Missed Sales'])
    assert demand.groupby(['scope','history_index',*KEYS]).demand.nunique().eq(1).all()
    ordered=paths.sort_values(['scope','candidate_id',*KEYS,'history_index'])
    previous=ordered.groupby(['scope','candidate_id',*KEYS])['End Inventory'].shift(1)
    known=previous.notna()
    assert (previous[known]+ordered.loc[known,'Receipts']).eq(ordered.loc[known,'Start Inventory']).all()
    for scope,start in [('tuning',117),('evaluation',137)]:
        first=paths.loc[paths.scope.eq(scope)&paths.history_index.lt(start+2)]
        fields=KEYS+['history_index']
        for c in ['End Inventory','Sales','Missed Sales','Holding Cost','Shortage Cost']:
            assert first.groupby(fields)[c].nunique().eq(1).all()
    joined=orders.merge(paths[KEYS+['scope','candidate_id','history_index','Orders']],
        left_on=KEYS+['scope','candidate_id','decision_index'],right_on=KEYS+['scope','candidate_id','history_index'],validate='one_to_one',suffixes=('_trace','_engine'))
    assert joined.Orders_trace.eq(joined.Orders_engine).all()
    assert (orders.receipt_week-orders.forecast_origin).dt.days.eq(21).all()
    evaluation=pd.read_csv(p/'evaluation_comparison.csv')
    sku=pd.read_csv(p/'evaluation_metrics_sku.csv'); pattern=pd.read_csv(p/'evaluation_metrics_pattern.csv')
    for row in evaluation.itertuples():
        assert len(sku.loc[sku.candidate_id.eq(row.candidate_id)])==599
        assert abs(sku.loc[sku.candidate_id.eq(row.candidate_id)].total_cost.sum()-row.total_cost)<1e-8
        assert abs(pattern.loc[pattern.candidate_id.eq(row.candidate_id)].total_cost.sum()-row.total_cost)<1e-8
    result={'all_checks_passed':True,'path_rows':len(paths),'decision_explanation_rows':len(orders),
            'all_599_skus_preserved':True,'shared_initial_effect_verified':True,
            'artifacts':{f.name:sha256(f) for f in p.iterdir() if f.is_file() and f.name!='validation.json'}}
    (p/'validation.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print('Verified',len(paths),'state rows and',len(orders),'decision explanations')


if __name__=='__main__': main()
