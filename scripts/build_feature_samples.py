"""Phase 4 historical smoke run; no model training or official-test access."""
from pathlib import Path
import sys
import json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.config import ROOT
from src.eda import load_verified_history
from src.data_audit import sha256, reference_hashes
from src.feature_pipeline import FeaturePipeline


def main():
    """Export real inputs for four predeclared ablations and verify source invariance."""
    data, provenance=load_verified_history()
    before=reference_hashes()
    output=ROOT/'reports/features'
    output.mkdir(parents=True,exist_ok=True)
    result={'input':provenance,'cutoff':'2024-04-08','origins':['2024-03-11','2024-03-18'],'methods':{}}
    for method in ['raw','mask','weight','historical']:
        p=FeaturePipeline(); p.config['method']=method
        train=p.training(data,result['origins'],result['cutoff'])
        inference=p.inference(data,result['cutoff'])
        processed=p.processed(data,result['cutoff'])
        train.to_parquet(output/f'{method}_training.parquet',index=False)
        inference.to_parquet(output/f'{method}_inference.parquet',index=False)
        result['methods'][method]={'training_rows':len(train),'inference_rows':len(inference),
            'input_columns':list(inference.columns),'imputed_observations':int(processed.is_imputed.sum()),
            'effective_missing':int(processed.effective_sales.isna().sum())}
    result['reference_unchanged']=before==reference_hashes()
    result['code_hashes']={f'src/{n}.py':sha256(ROOT/f'src/{n}.py') for n in ['preprocessing','stockout_handler','features','targets','feature_pipeline']}
    result['artifacts']={p.name:sha256(p) for p in output.glob('*.parquet')}
    (output/'summary.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result['methods'],indent=2))


if __name__=='__main__':
    main()
