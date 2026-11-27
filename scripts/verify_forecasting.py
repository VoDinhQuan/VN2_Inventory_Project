"""Verify complete OOF coverage, temporal cutoffs, crossing repair and artifact provenance."""
from pathlib import Path
import sys,json
import xml.etree.ElementTree as ET
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pandas as pd
from src.config import ROOT
from src.data_audit import reference_hashes,sha256
from src.model_registry import load_bundle


def main() -> None:
    """Independent integrity checks after training and evaluation complete."""
    output=ROOT/'results/forecasting'; d=pd.read_parquet(output/'oof_predictions.parquet')
    summary=json.loads((output/'summary.json').read_text())
    audit=json.loads((ROOT/'reports/data_audit/summary.json').read_text())
    assert reference_hashes()==audit['reference_hashes']
    assert sha256(ROOT/'data/processed/historical_long.parquet')==summary['input']['source_sha256']
    assert sha256(ROOT/'docs/PHASE6_PROTOCOL.md')==summary['protocol_sha256']
    assert all(sha256(ROOT/k)==v for k,v in summary['code_hashes'].items())
    assert d.groupby(['model','horizon']).size().eq(599*38).all()
    assert d.groupby(['model','forecast_origin','horizon']).size().eq(599).all()
    assert not d.duplicated(['model','Store','Product','forecast_origin','horizon']).any()
    assert d.prediction.notna().all() and d.prediction.ge(0).all()
    assert pd.to_datetime(d.fit_cutoff).le(d.forecast_origin).all()
    assert (d.target_week-d.forecast_origin).dt.days.eq(d.horizon*7).all()
    assert d.target_week.max()==pd.Timestamp('2024-04-08')
    q=d.loc[d['quantile'].notna()].pivot(index=['Store','Product','forecast_origin','horizon'],columns='quantile',values='prediction')
    assert q.diff(axis=1).iloc[:,1:].ge(0).all().all()
    metadata=[]
    for path in (ROOT/'models/phase6').glob('*_final.joblib'):
        b=load_bundle(path)
        assert pd.Timestamp(b['cutoff'])==pd.Timestamp('2024-04-08')
        metadata.append({'file':path.name,'family':b['family'],'params':b['params'],'cutoff':b['cutoff'],
                         'iterations':b['iterations'],'training_rows':b['training_rows'],'features':b['schema'].columns,
                         'categorical_vocabulary':b['schema'].categories,'sha256':sha256(path)})
    tests=[s.attrib for s in ET.parse(ROOT/'reports/forecasting_pytest.xml').getroot().iter('testsuite')]
    assert all(int(t[k])==0 for t in tests for k in ['failures','errors','skipped'])
    result={'all_599_skus_present_every_origin_horizon':True,'temporal_alignment_valid':True,'crossing_after_repair':0,
            'source_hashes_verified':True,'tests':tests,'final_models':metadata,
            'artifacts':{str(p.relative_to(ROOT)):sha256(p) for p in output.rglob('*') if p.is_file() and p.name!='validation.json'}}
    (output/'validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Verified',len(d),'OOF rows;',len(metadata),'final models;',len(tests),'test suites')


if __name__=='__main__': main()
