"""Render the thesis from audited local facts; never train, tune or rewrite research artifacts."""
from pathlib import Path
import ast
import hashlib
import json
import re
import shutil
import sys
import xml.etree.ElementTree as ET
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from src.config import ROOT
from src.data_audit import sha256

OUT=ROOT/'reports/thesis'
RUN='20261127T195727_7863611b'
OFF=ROOT/'results/official_test'/RUN


def vn(value: float, decimals: int=0) -> str:
    """Vietnamese separators; values are never silently filled if undefined."""
    if pd.isna(value):return 'Không xác định'
    return f'{value:,.{decimals}f}'.replace(',','_').replace('.',',').replace('_','.')


def main() -> None:
    OUT.mkdir(parents=True,exist_ok=True)
    facts={};lineage={};tables={};sources={}
    def source(relative):
        p=ROOT/relative;sources[relative]=sha256(p);return p
    def csv(relative):return pd.read_csv(source(relative))
    def js(relative):return json.loads(source(relative).read_text(encoding='utf-8'))
    def fact(key,value,relative,selector,decimals=0,percent=False):
        facts[key]=vn(float(value)*(100 if percent else 1),decimals)
        lineage[key]={'value':value,'rendered':facts[key],'source':relative,'sha256':sha256(ROOT/relative),'selector':selector,'percentage':percent}
    def table(key,title,frame,relative,columns,decimals=4,percents=()):
        ordinals={'forecast':'6.1','historical_horizon':'6.2','calibration':'6.3','policies':'6.4',
                  'official':'6.5','weekly':'6.6','official_horizon':'6.7','ablation':'6.8','lead':'6.9','stability':'6.10'}
        if key in ordinals:title=re.sub(r'^\d+\.\d+',ordinals[key],title)
        f=frame[list(columns)].copy()
        for c in f:
            if pd.api.types.is_numeric_dtype(f[c]):
                places=0 if c in {'horizon','n','series_count','total_sales','lost_sales','lead_time','protection_period','terminal_pipeline','rows','columns','weeks'} else decimals
                f[c]=f[c].map(lambda v:vn(v*100 if c in percents else v,places))
            else:f[c]=f[c].fillna('—').astype(str)
        f=f.rename(columns=columns)
        rows=['| '+' | '.join(f.columns)+' |','| '+' | '.join(['---']*len(f.columns))+' |']
        rows+=['| '+' | '.join(str(v).replace('|','/') for v in row)+' |' for row in f.itertuples(index=False,name=None)]
        text=f'**Bảng {title}**\n\n'+'\n'.join(rows)+f'\n\nNguồn: `{relative}`; bản trích xuất giữ nguyên scope của artifact. Đơn vị và phần trăm được ghi trong tiêu đề cột.\n'
        facts['table.'+key]=text
        frame[list(columns)].to_csv(OUT/'tables'/f'{key}.csv',index=False)
        tables[key]={'title':title,'source':relative,'source_sha256':sha256(ROOT/relative),'rows':len(frame),'columns':columns,'artifact':f'tables/{key}.csv'}
    (OUT/'tables').mkdir(exist_ok=True)
    hist=js('reports/eda/summary.json');fileinv=csv('reports/data_audit/file_inventory.csv')
    require_history=source('data/processed/historical_long.parquet')
    if sha256(require_history)!=hist['source_sha256']:raise ValueError('Historical processed data does not match audited EDA input')
    for key,field,dec,pct in [('observations','observations',0,False),('sales','total_sales',0,False),('zeros','zero_sales',0,False),('zero_pct','zero_ratio',4,True),('false_flags','false_flags',0,False),('false_pct','stockout_ratio',4,True),('zero_true','zero_true',0,False),('missing','missing_cells',0,False),('outliers','upper_outliers',0,False)]:
        fact('hist.'+key,hist[field],'reports/eda/summary.json',field,dec,pct)
    for key,col in [('stores','stores'),('products','products'),('pairs','unique_pairs')]:
        fact('hist.'+key,int(fileinv.iloc[0][col]),'reports/data_audit/file_inventory.csv',f'row0.{col}')
    sales=fileinv.loc[fileinv.file.eq('Week 0 - 2024-04-08 - Sales.csv')].iloc[0]
    fact('hist.weeks',int(sales.weeks),'reports/data_audit/file_inventory.csv','Week0Sales.weeks')
    table('files','3.1. Schema các CSV gốc',fileinv,'reports/data_audit/file_inventory.csv',{'file':'Tệp','rows':'Dòng','columns':'Cột','weeks':'Tuần','encoding':'Encoding'},0)
    segments=csv('reports/eda/tables/counts_demand_segment.csv')
    table('segments','3.3. Phân nhóm mô tả toàn lịch sử',segments,'reports/eda/tables/counts_demand_segment.csv',{'demand_segment':'Nhóm','series_count':'Số chuỗi','total_sales':'Sản lượng (đơn vị)','series_share':'Tỷ lệ chuỗi (%)','volume_share':'Tỷ lệ sản lượng (%)'},4,('series_share','volume_share'))
    metrics=csv('results/forecasting/metrics_overall.csv')
    table('forecast','6.1. Sai số historical rolling validation, gộp H1–H3',metrics,'results/forecasting/metrics_overall.csv',{'model':'Mô hình','MAE':'MAE (đơn vị)','RMSE':'RMSE (đơn vị)','WAPE':'WAPE (%)','Bias':'Bias (đơn vị)','MASE':'MASE'},4,('WAPE',))
    horizons=csv('results/forecasting/metrics_horizon.csv')
    hsel=horizons.loc[horizons.model.isin(['sba','catboost_mask_scale1','lightgbm_mask_scale1'])]
    table('historical_horizon','6.2. Sai số theo chân trời trên lịch sử',hsel,'results/forecasting/metrics_horizon.csv',{'model':'Mô hình','horizon':'H','MAE':'MAE','RMSE':'RMSE','WAPE':'WAPE (%)','Bias':'Bias'},4,('WAPE',))
    official=csv(f'results/official_test/{RUN}/comparison.csv')
    table('official','6.4. Kết quả Official Test, chi phí Week3–8',official,f'results/official_test/{RUN}/comparison.csv',{'experiment':'EXP','forecast_model':'Forecast','policy':'Policy','score':'Cost (EUR)','holding_cost':'Holding (EUR)','shortage_cost':'Shortage (EUR)','fill_rate':'Fill (%)','cost_reduction':'Giảm cost (%)','MAE':'MAE (đơn vị)'},4,('fill_rate','cost_reduction'))
    for exp in ['EXP01','EXP03','EXP06S']:
        row=official.loc[official.experiment.eq(exp)].iloc[0]
        for field in ['score','setup','holding_cost','shortage_cost','fill_rate','cost_reduction','MAE','lost_sales']:
            fact(exp+'.'+field,float(row[field]),f'results/official_test/{RUN}/comparison.csv',f'experiment={exp}.{field}',4 if field in ['fill_rate','cost_reduction','MAE'] else 1,field in ['fill_rate','cost_reduction'])
    a=official.set_index('experiment')
    fact('delta.fill',float(a.loc['EXP01','fill_rate']-a.loc['EXP03','fill_rate']),f'results/official_test/{RUN}/comparison.csv','EXP01.fill_rate-EXP03.fill_rate',4,True)
    fact('delta.cost',float(a.loc['EXP01','score']-a.loc['EXP03','score']),f'results/official_test/{RUN}/comparison.csv','EXP01.score-EXP03.score',1)
    for model in ['sba','catboost_mask_scale1']:
        row=metrics.loc[metrics.model.eq(model)].iloc[0]
        fact(model+'.MAE',float(row.MAE),'results/forecasting/metrics_overall.csv',f'model={model}.MAE',4)
    weekly=csv(f'results/official_test/{RUN}/weekly_costs.csv').pivot(index='experiment',columns='Week',values='Cost').reset_index()
    table('weekly','6.5. Chi phí từng tuần; Week1–2 chỉ là setup',weekly,f'results/official_test/{RUN}/weekly_costs.csv',{'experiment':'EXP',**{i:f'W{i} (EUR)' for i in range(1,9)}},1)
    oh=csv(f'results/official_test/{RUN}/forecast_metrics_horizon.csv').rename(columns={'model':'experiment'})
    table('official_horizon','6.6. Forecast metric Official Test theo H, không cùng support tuần với score',oh.loc[oh.experiment.isin(['EXP01','EXP03','EXP06S'])],f'results/official_test/{RUN}/forecast_metrics_horizon.csv',{'experiment':'EXP','horizon':'H','n':'Số dự báo','MAE':'MAE','RMSE':'RMSE','WAPE':'WAPE (%)','Bias':'Bias'},4,('WAPE',))
    pol=csv('results/policy_validation/evaluation_comparison.csv')
    table('policies','6.3. Policy trên 20 tuần historical evaluation',pol,'results/policy_validation/evaluation_comparison.csv',{'family':'Policy','total_cost':'Cost (EUR)','holding_cost':'Holding (EUR)','shortage_cost':'Shortage (EUR)','fill_rate':'Fill (%)','lost_sales':'Lost units','average_inventory':'Tồn/SKU-tuần'},4,('fill_rate',))
    ab=csv(f'results/ablation/{RUN}/official_ablation.csv')
    table('ablation','6.7. Ablation: variant trừ reference',ab,f'results/ablation/{RUN}/official_ablation.csv',{'reference':'Reference','variant':'Variant','contrast':'So sánh','cost_difference':'Δcost (EUR)','fill_rate_difference':'Δfill (điểm %)','MAE_difference':'ΔMAE'},4,('fill_rate_difference',))
    lead=csv(f'results/sensitivity/{RUN}/lead_time_sensitivity.csv')
    table('lead','6.8. What-if lead time trên lịch sử, không phải Official Test',lead,f'results/sensitivity/{RUN}/lead_time_sensitivity.csv',{'lead_time':'L (tuần)','protection_period':'L+R (tuần)','total_cost':'Cost (EUR)','terminal_pipeline':'Pipeline cuối (đơn vị)'},1)
    stab=csv(f'results/ablation/{RUN}/stability_summary.csv')
    table('stability','6.9. Độ ổn định mức giảm chi phí qua các block historical',stab,f'results/ablation/{RUN}/stability_summary.csv',{c:c for c in stab},4)
    calibration=csv('results/forecasting/quantile_calibration.csv')
    table('calibration','6.10. Historical quantile sau rearrangement',calibration.loc[calibration.variant.eq('prediction')],'results/forecasting/quantile_calibration.csv',{'horizon':'H','quantile':'q','n':'Số dự báo','pinball_loss':'Pinball (đơn vị)','coverage':'Coverage (%)'},4,('coverage',))
    selected=js('results/forecasting/selected_params.json');facts['selected.params']=json.dumps(selected,ensure_ascii=False,indent=2)
    # Saved QA results are historical evidence, not a newly run full pytest claim.
    qa='reports/qa/runs/20261127T201826_f517e27d'
    root=ET.parse(source(qa+'/tests.xml')).getroot();suite=root.find('testsuite')
    for field in ['tests','failures','errors','skipped']:fact('qa.'+field,int(suite.attrib[field]),qa+'/tests.xml','testsuite@'+field)
    smoke=js(qa+'/agent_smoke.json');fact('qa.smoke',smoke['checks_count'],qa+'/agent_smoke.json','checks_count')
    repro=js('reports/qa/isolated_reproduction.json')
    fact('repro.seconds',repro['seconds'],'reports/qa/isolated_reproduction.json','seconds',2)
    for folder in ['baselines','forecasting']:
        for field in ['rows','max_prediction_absolute_difference']:
            fact('repro.'+folder+'.'+field,repro['comparisons'][folder][field],'reports/qa/isolated_reproduction.json',f'comparisons.{folder}.{field}')
    db=js(qa+'/database.json')
    for name,value in db['physical_and_provenance']['counts'].items():fact('db.'+name,value,qa+'/database.json','physical_and_provenance.counts.'+name)
    figures={}
    files={'3_1_distribution':'reports/eda/figures/01_distribution.png','3_2_weekly':'reports/eda/figures/02_weekly_trend.png','3_3_zero_flags':'reports/eda/figures/08_zero_stockout_cross.png','3_4_segments':'reports/eda/figures/11_demand_segments.png','6_1_actual':f'reports/final_experiments/{RUN}/actual_forecast.png','6_2_cost':f'reports/final_experiments/{RUN}/cost_breakdown.png','6_3_inventory':f'reports/final_experiments/{RUN}/inventory_trajectory.png','6_4_heatmap':f'results/sensitivity/{RUN}/heatmap_EXP03.png','6_5_tradeoff':'results/policy_validation/cost_service_evaluation.png','6_6_shap':'results/forecasting/figures/shap_catboost_mask_scale1.png'}
    (OUT/'figures').mkdir(exist_ok=True)
    for key,relative in files.items():
        path=source(relative);target=OUT/'figures'/(key+'.png');shutil.copy2(path,target)
        figures[key]={'source':relative,'sha256':sha256(path),'artifact':f'figures/{key}.png'}
    diagram_titles={'use_cases':'5.2. Use case của lớp CLI/repository đã triển khai ở Phase9','activity_import':'5.3. Activity nhập dữ liệu','activity_decision':'5.4. Activity ra quyết định','sequence_import':'5.5. Sequence nhập snapshot','sequence_decision':'5.6. Sequence dự báo–đặt hàng','dfd_context':'5.7. DFD mức ngữ cảnh','dfd_level1':'5.8. DFD mức1','architecture':'5.1. Kiến trúc hệ thống','erd':'5.9. ERD database'}
    for key,title in diagram_titles.items():
        number=re.match(r'5\.(\d+)',title)
        title=re.sub(r'^5\.\d+',f'5.{int(number.group(1))+1}',title)
        rel=f'docs/diagrams/{key}.mmd';text=source(rel).read_text(encoding='utf-8')
        facts['diagram.'+key]=f'**Hình {title}**\n\n```mermaid\n{text.rstrip()}\n```\n\nNguồn: `{rel}`. Sơ đồ có thể chỉnh sửa; lớp giao diện Streamlit Phase10 được giải thích bổ sung trong nội dung chương.\n'
    rel='reports/thesis/diagrams/current_system.mmd'
    facts['diagram.current']='**Hình 5.1. Kiến trúc hiện tại từ UI tới dữ liệu và pipeline nghiên cứu**\n\n```mermaid\n'+source(rel).read_text(encoding='utf-8').rstrip()+'\n```\n\nNguồn: tổng hợp theo `dashboard/app.py`, `dashboard/services/`, `src/` và validated import Phase11; source sơ đồ: `reports/thesis/diagrams/current_system.mmd`.\n'
    # Explicitly read every project-owned Python source and relevant documentation.
    inventory=[]
    for folder in ['src','scripts','dashboard','tests','docs']:
        for path in sorted((ROOT/folder).rglob('*')):
            if path.suffix not in {'.py','.md','.mmd'} or not path.is_file():continue
            raw=path.read_bytes();text=raw.decode('utf-8-sig');entry={'path':path.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(raw).hexdigest(),'lines':len(text.splitlines())}
            if path.suffix=='.py':
                tree=ast.parse(text);entry['definitions']=[n.name for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))]
            inventory.append(entry)
    schema=source('database/schema.sql');shutil.copy2(schema,OUT/'database_schema.sql')
    dictionary=source('docs/DATA_DICTIONARY.md').read_text(encoding='utf-8')
    lines=dictionary.splitlines();dictionary_out=['# Phụ lục. Data Dictionary đầy đủ','',
        'Nguồn nguyên văn: `docs/DATA_DICTIONARY.md`, hash trong artifact_hashes.json; nội dung mô tả schema đã kiểm định, không phải số liệu mới. Chỉ bổ sung caption cho các bảng và điều chỉnh đường link tương đối.','']
    table_no=1
    for i,line in enumerate(lines):
        if line.startswith('|') and (i==0 or not lines[i-1].startswith('|')):
            table_no+=1;dictionary_out += [f'**Bảng A.{table_no}. Từ điển schema VN2 — phần {table_no-1}**','', 'Nguồn: `docs/DATA_DICTIONARY.md` và column_schema.csv của Data Audit.','']
        dictionary_out.append(line.replace('](../','](../../'))
    (OUT/'APPENDIX_DATA_DICTIONARY.md').write_text('\n'.join(dictionary_out)+'\n',encoding='utf-8')
    (OUT/'source_read_inventory.json').write_text(json.dumps(inventory,ensure_ascii=False,indent=2),encoding='utf-8')
    (OUT/'evidence_ledger.json').write_text(json.dumps(lineage,ensure_ascii=False,indent=2),encoding='utf-8')
    (OUT/'table_manifest.json').write_text(json.dumps(tables,ensure_ascii=False,indent=2),encoding='utf-8')
    (OUT/'figure_manifest.json').write_text(json.dumps(figures,ensure_ascii=False,indent=2),encoding='utf-8')
    (OUT/'artifact_hashes.json').write_text(json.dumps(sources,ensure_ascii=False,indent=2),encoding='utf-8')
    pattern=re.compile(r'\{\{([A-Za-z0-9_.]+)\}\}')
    rendered=[];bindings=[]
    for path in sorted((OUT/'templates').glob('*.md')):
        target=(ROOT/'docs'/path.name[4:]) if path.name.startswith('doc_') else OUT/path.name
        def replace(match):
            key=match.group(1)
            if key not in facts:raise KeyError(f'Unknown fact {key} in {path}')
            bindings.append({'file':target.relative_to(ROOT).as_posix(),'key':key,'rendered':facts[key]})
            return facts[key]
        body=pattern.sub(replace,path.read_text(encoding='utf-8'))
        target.write_text(body,encoding='utf-8')
        if re.match(r'^0[0-7]_',path.name):rendered.append(body)
    (OUT/'THESIS_FULL.md').write_text('\n\n---\n\n'.join(rendered)+'\n\n---\n\n'+(OUT/'BIBLIOGRAPHY.md').read_text(encoding='utf-8'),encoding='utf-8')
    index=['# Danh mục bảng và hình','', 'Số thứ tự theo chương; hình Mermaid là sơ đồ, không có đơn vị đo. Đơn vị của biểu đồ định lượng nằm trong caption.','', '| Loại/số | Tiêu đề | Chương |','|---|---|---|']
    for chapter in sorted(OUT.glob('0[1-7]_*.md')):
        for kind,number,title in re.findall(r'\*\*(Bảng|Hình)\s*(\d+\.\d+)\.\s*(.*?)\*\*',chapter.read_text(encoding='utf-8')):
            index.append(f'| {kind} {number} | {title} | [{chapter.name}]({chapter.name}) |')
    (OUT/'TABLE_FIGURE_INDEX.md').write_text('\n'.join(index)+'\n',encoding='utf-8')
    (OUT/'render_bindings.json').write_text(json.dumps(bindings,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'facts':len(lineage),'tables':len(tables),'figures':len(figures),'source_files_read':len(inventory),'templates_rendered':len(list((OUT/'templates').glob('*.md'))),'bindings':len(bindings)},ensure_ascii=False))


if __name__=='__main__':main()
