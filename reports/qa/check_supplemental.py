"""Reproducible Phase11 supplemental evidence; no canonical outputs are written."""
from pathlib import Path
import ast
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import nbformat
import numpy as np
import pandas as pd
from src.config import ROOT
from src.qa import require

notebooks=[]
for path in sorted((ROOT/'notebooks').glob('*.ipynb')):
    book=nbformat.read(path,as_version=4);nbformat.validate(book)
    cells=[c for c in book.cells if c.cell_type=='code']
    for cell in cells:ast.parse(cell.source)
    notebooks.append({'path':str(path.relative_to(ROOT)),'code_cells':len(cells),'schema_and_python_syntax':'passed'})

d=pd.read_parquet(ROOT/'results/forecasting/oof_predictions.parquet')
cal=pd.read_csv(ROOT/'results/forecasting/quantile_calibration.csv');checks=0;max_diff=0.
for row in cal.itertuples():
    group=d.loc[d.model.eq(row.model)&d.horizon.eq(row.horizon)&d['quantile'].eq(row.quantile)]
    y=group.actual.to_numpy();p=group[row.variant].to_numpy();q=row.quantile
    loss=float(np.where(y>=p,q*(y-p),(1-q)*(p-y)).mean())
    coverage=float(np.count_nonzero(y<=p)/len(y))
    delta=max(abs(loss-row.pinball_loss),abs(coverage-row.coverage));max_diff=max(max_diff,delta)
    require(delta<1e-12,'Pinball/coverage mismatch');checks+=2
keys=['Store','Product','forecast_origin','horizon']
quant=d.loc[d['quantile'].notna()].pivot(index=keys,columns='quantile',values='prediction')
require((np.diff(quant.to_numpy(),axis=1)>=0).all(),'Quantile crossing remains')

repro=json.loads((ROOT/'reports/qa/isolated_reproduction.json').read_text())
trial_counts={}
for family in ['lightgbm','catboost']:
    trials=pd.read_csv(ROOT/repro['sandbox']/f'results/forecasting/optuna_{family}.csv')
    require(len(trials)==2 and trials.state.eq('COMPLETE').all(),'Incomplete reproduction trials')
    trial_counts[family]=len(trials)

from src.feature_panel_v2 import feature_panel as v2
from src.forecasting import feature_panel as v1
from src.eda import load_verified_history
history,_=load_verified_history();equivalence=[]
for method in ['raw','mask']:
    for scaling in [False,True]:
        a=v1(history,method,scaling);b=v2(history,method,scaling)
        pd.testing.assert_frame_equal(a,b)
        equivalence.append({'method':method,'scaling':scaling,'rows':len(a),'complete_history_v1_v2_equal':True})
report={'status':'passed','notebooks':notebooks,'notebooks_executed_in_phase11':False,
        'independent_quantile_metric_checks':checks,'max_abs_difference':max_diff,
        'ordered_quantile_vectors':len(quant),'reproduced_completed_trials':trial_counts,
        'complete_data_feature_equivalence':equivalence}
(ROOT/'reports/qa/supplemental.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2))
