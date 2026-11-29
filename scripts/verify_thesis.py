"""Independent document/number/provenance checks; no training or new Official Test decisions."""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import argparse
import json
import re
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pandas as pd
from src.config import ROOT
from src.data_audit import sha256
from src.qa import verify_completed,require
from scripts.run_all_checks import snapshot

OUT=ROOT/'reports/thesis'


def verify_table(key: str, item: dict) -> None:
    """Reconstruct the declared table support directly from its source, independently of renderer."""
    source=pd.read_csv(ROOT/item['source'])
    if key=='weekly':source=source.pivot(index='experiment',columns='Week',values='Cost').reset_index()
    elif key=='historical_horizon':source=source.loc[source.model.isin(['sba','catboost_mask_scale1','lightgbm_mask_scale1'])]
    elif key=='official_horizon':
        source=source.rename(columns={'model':'experiment'})
        source=source.loc[source.experiment.isin(['EXP01','EXP03','EXP06S'])]
    elif key=='calibration':source=source.loc[source.variant.eq('prediction')]
    # JSON converts integer column names to strings; pivot requires conversion back.
    columns=[int(c) if key=='weekly' and c.isdigit() else c for c in item['columns']]
    expected=source[columns].reset_index(drop=True);expected.columns=expected.columns.map(str)
    expected.columns.name=None  # CSV cannot serialize the pivot column-axis name.
    actual=pd.read_csv(OUT/item['artifact'])
    pd.testing.assert_frame_equal(expected,actual,check_dtype=False,atol=1e-12,rtol=0)


def main() -> None:
    parser=argparse.ArgumentParser(description=__doc__);parser.parse_args()
    checks=[]
    def check(name,callback):
        try:
            value=callback();checks.append({'name':name,'status':'passed','details':value})
        except Exception as error:checks.append({'name':name,'status':'failed','error':str(error)})
    def hashes():
        source=json.loads((OUT/'artifact_hashes.json').read_text(encoding='utf-8'))
        for path,digest in source.items():require(sha256(ROOT/path)==digest,f'Changed thesis input {path}')
        return {'inputs_checked':len(source)}
    check('artifact_checksums',hashes)
    def tables():
        items=json.loads((OUT/'table_manifest.json').read_text(encoding='utf-8'))
        for key,item in items.items():verify_table(key,item)
        return {'quantitative_tables':len(items),'rows':sum(i['rows'] for i in items.values())}
    check('table_values_and_support',tables)
    def figures():
        items=json.loads((OUT/'figure_manifest.json').read_text(encoding='utf-8'))
        for key,item in items.items():require(sha256(OUT/item['artifact'])==item['sha256']==sha256(ROOT/item['source']),f'Figure changed {key}')
        return {'byte_identical_copied_pngs':len(items),'mermaid_rendered_in_phase12':False}
    check('figures_are_real_artifact_copies',figures)
    def bindings():
        values=json.loads((OUT/'render_bindings.json').read_text(encoding='utf-8'))
        for value in values:require(value['rendered'] in (ROOT/value['file']).read_text(encoding='utf-8'),f'Broken render binding {value["file"]}:{value["key"]}')
        return {'verified_bindings':len(values),'numeric_facts':len(json.loads((OUT/'evidence_ledger.json').read_text(encoding='utf-8')))}
    check('numbers_and_generated_content_across_documents',bindings)
    def numeric_ledger():
        import xml.etree.ElementTree as ET
        ledger=json.loads((OUT/'evidence_ledger.json').read_text(encoding='utf-8'));cache={}
        for key,item in ledger.items():
            path=ROOT/item['source'];selector=item['selector']
            if path.suffix=='.csv':
                if str(path) not in cache:cache[str(path)]=pd.read_csv(path)
                frame=cache[str(path)]
                if selector.startswith('row0.'):actual=frame.iloc[0][selector.split('.',1)[1]]
                elif selector=='Week0Sales.weeks':actual=frame.loc[frame.file.eq('Week 0 - 2024-04-08 - Sales.csv'),'weeks'].iloc[0]
                elif selector.startswith(('experiment=','model=')):
                    condition,column=selector.rsplit('.',1);name,value=condition.split('=')
                    actual=frame.loc[frame[name].eq(value),column].iloc[0]
                elif selector=='EXP01.fill_rate-EXP03.fill_rate':
                    f=frame.set_index('experiment');actual=f.loc['EXP01','fill_rate']-f.loc['EXP03','fill_rate']
                elif selector=='EXP01.score-EXP03.score':
                    f=frame.set_index('experiment');actual=f.loc['EXP01','score']-f.loc['EXP03','score']
                else:raise ValueError('Unknown numeric selector: '+selector)
            elif path.suffix=='.xml':actual=int(ET.parse(path).getroot().find('testsuite').attrib[selector.split('@')[1]])
            else:
                actual=json.loads(path.read_text(encoding='utf-8'))
                for field in selector.split('.'):actual=actual[field]
            require(abs(float(actual)-float(item['value']))<1e-12,'Ledger differs from source: '+key)
            shown=float(actual)*(100 if item['percentage'] else 1)
            decimals=len(item['rendered'].split(',')[1]) if ',' in item['rendered'] else 0
            formatted=f'{shown:,.{decimals}f}'.replace(',','_').replace('.',',').replace('_','.')
            require(formatted==item['rendered'],'Wrong percent/unit/rounding: '+key)
        return {'facts_independently_resolved_to_source':len(ledger),'rounding_and_percent_conversions_checked':True}
    check('independent_numeric_ledger_resolution',numeric_ledger)
    chapters=sorted(OUT.glob('0[1-7]_*.md'))
    def structure():
        require(len(chapters)==7,'Seven chapters required')
        for chapter in chapters:
            text=chapter.read_text(encoding='utf-8')
            require(len(text.split())>=650,'Chapter is too short to be a substantive draft')
            require('{{' not in text and '}}' not in text,'Unresolved data placeholder')
            for kind in ['Bảng','Hình']:
                labels=re.findall(r'\*\*'+kind+r'\s*(\d+)\.(\d+)\.',text)
                nums=[int(i[1]) for i in labels]
                require(nums==list(range(1,len(nums)+1)),f'Duplicate/nonsequential {kind} labels in {chapter.name}: {nums}')
        defense=(ROOT/'docs/DEFENSE_QUESTIONS.md').read_text(encoding='utf-8')
        qs=re.findall(r'^## Q(\d{2})\.',defense,re.M)
        require(len(qs)>=50 and qs==[f'{i:02}' for i in range(1,len(qs)+1)],'Need >=50 unique sequential defense questions')
        for rq in range(1,6):require(f'RQ{rq}' in chapters[-1].read_text(encoding='utf-8'),'RQ without conclusion')
        defense_docs=['DEFENSE_QUESTIONS','ALGORITHM_EXPLANATIONS','DEMO_SCRIPT','PRESENTATION_OUTLINE','DEFENSE_SCRIPT','CONTRIBUTIONS','FINAL_CHECKLIST']
        for name in defense_docs:
            text=(ROOT/f'docs/{name}.md').read_text(encoding='utf-8')
            require('{{' not in text,'Unresolved defense placeholder')
        return {'chapters':7,'defense_documents':len(defense_docs),'questions':len(qs),'research_questions_with_conclusions':5,
                'word_counts_whitespace':{c.name:len(c.read_text(encoding='utf-8').split()) for c in chapters}}
    check('structure_numbering_and_research_questions',structure)
    def citations():
        verified=json.loads((OUT/'source_verification/VERIFIED_SOURCES.json').read_text(encoding='utf-8'))['entries']
        bibliography=(OUT/'BIBLIOGRAPHY.md').read_text(encoding='utf-8');bib=(OUT/'bibliography.bib').read_text(encoding='utf-8')
        keys={e['key'] for e in verified};anchors=set(re.findall(r'<a id="([^"]+)"',bibliography))
        bibkeys=set(re.findall(r'@\w+\{([^,]+),',bib))
        require(keys==anchors==bibkeys,'Bibliography/verified list/BibTeX disagree')
        used=set()
        for chapter in chapters:
            used.update(re.findall(r'BIBLIOGRAPHY\.md#([A-Za-z0-9]+)',chapter.read_text(encoding='utf-8')))
        require(used<=keys,'Unverified citation')
        crossref=json.loads((OUT/'source_verification/crossref_metadata.json').read_text(encoding='utf-8'))
        require({x['DOI'].lower() for x in crossref}=={'10.1057/jors.1972.50','10.1057/palgrave.jors.2601841','10.1016/j.ijforecast.2004.10.001','10.2307/1913643'},'DOI evidence mismatch')
        return {'verified_sources':len(keys),'cited_sources':len(used),'crossref_dois_checked':len(crossref),'style':'APA7 provisional','live_urls_rechecked_by_validator':False}
    check('citations_and_doi_metadata',citations)
    def links():
        files=[*chapters,OUT/'00_FRONT_MATTER.md',OUT/'README.md',OUT/'APPENDIX_EVIDENCE.md']
        checked=0
        for path in files:
            text=path.read_text(encoding='utf-8')
            for target in re.findall(r'\]\(([^)]+)\)',text):
                if target.startswith(('http','mailto:','#')):continue
                relative=target.split('#')[0]
                if (path.parent/relative).resolve()==(OUT/'VALIDATION.md').resolve():continue  # This run generates its own report after checks.
                require((path.parent/relative).is_file(),f'Broken link {path.name}: {target}')
                checked+=1
        return {'local_links_checked':checked}
    check('local_links',links)
    def protocol():
        import yaml
        b=yaml.safe_load((ROOT/'configs/backtesting.yaml').read_text(encoding='utf-8'))
        ml=yaml.safe_load((ROOT/'configs/models/experiment.yaml').read_text(encoding='utf-8'))
        final=yaml.safe_load((ROOT/'configs/experiments/final.yaml').read_text(encoding='utf-8'))
        require(ml['seed']==final['seed']==2026 and ml['trials_per_family']==2,'Protocol constants changed')
        require(b['initial_training']==117 and b['validation_weeks']==40 and b['horizons']==[1,2,3],'Baseline chronology changed')
        require(ml['oof_origin_indices']==[116,153] and len(final['experiments'])==16,'Support/count changed')
        require(final['quantile']==.9 and final['safety_factor']==0 and final['point_coverage']==3,'Policy constants changed')
        costs=pd.read_csv(ROOT/'results/official_test/20261127T195727_7863611b/comparison.csv').set_index('experiment')
        weekly=pd.read_csv(ROOT/'results/official_test/20261127T195727_7863611b/weekly_costs.csv')
        for name,row in costs.iterrows():
            data=weekly.loc[weekly.experiment.eq(name)]
            require(abs(data.loc[data.Week.ge(3),'Cost'].sum()-row.score)<1e-9,'Score window wrong')
            require(abs(data.loc[data.Week.le(2),'Cost'].sum()-row.setup)<1e-9,'Setup wrong')
        return {'experiments':len(costs),'score_window':[3,8],'setup_window':[1,2],'baseline_config_read':b,'no_new_model_or_policy_experiment':True}
    check('protocol_constants_and_cost_windows',protocol)
    def timing():
        script=(ROOT/'docs/DEFENSE_SCRIPT.md').read_text(encoding='utf-8')
        segments=re.findall(r'^## (\d{2}):(\d{2})–(\d{2}):(\d{2})',script,re.M)
        previous=0
        for a,b,c,d in segments:
            start=60*int(a)+int(b);end=60*int(c)+int(d)
            require(start==previous and end>start,'Speech time budget gap/overlap')
            previous=end
        require(previous==900 and len(segments)==12,'Speech outline must budget15minutes')
        return {'planned_seconds':previous,'sections':len(segments),'actual_spoken_timing_measured':False}
    check('presentation_time_budget_not_measured_duration',timing)
    def immutable():
        before=json.loads((OUT/'input_snapshot_before.json').read_text(encoding='utf-8'))
        after=snapshot();require(before==after,'Raw/model/DB/canonical result changed during Phase12')
        return {'raw_files':len(after['reference']),'model_bundles':len(after['models']),'canonical_result_files':len(after['canonical_results']),'database_sha256':after['database_sha256']}
    check('immutable_scientific_inputs',immutable)
    check('canonical_frozen_run_provenance',verify_completed)
    report={'checked_at':datetime.now(ZoneInfo('Asia/Saigon')).isoformat(),'status':'passed' if all(x['status']=='passed' for x in checks) else 'failed',
            'checks':checks,'full_pytest_rerun_in_phase12':False,'training_rerun_in_phase12':False,'official_decisions_rerun_in_phase12':False,
            'limitations':['Semantic correctness of every unbound prose numeral needs human review; config counts and all generated numeric tables checked.',
                           'No university formatting guide; no DOCX/PDF/slide rendering or spoken-time rehearsal certified.',
                           'Bibliography URLs verified during authoring; validator checks captured metadata and citation consistency, not current internet availability.']}
    (OUT/'VALIDATION.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    rows=['# Kiểm chứng bản thảo Phase12','',f"Trạng thái: **{report['status']}**. Thời điểm: {report['checked_at']}.",'',
          '| Phép kiểm | Kết quả |','|---|---|']
    rows += [f"| {c['name']} | {c['status']} |" for c in checks]
    rows += ['','Xem VALIDATION.json cho counts/chi tiết. Không chạy lại toàn pytest, train hoặc quyết định Official Test trong Phase12. XML/tests/retrain được dẫn trong luận văn là evidence Phase11.',
             '', 'Lần kiểm tra đầu được giữ tại VALIDATION.initial.json: fail do metadata tên trục pivot không tồn tại trong CSV và liên kết tới chính report chưa được tạo. Verifier đã sửa hai contract này rồi chạy lại; không thay dữ liệu thực nghiệm.',
             '','Các số metric lặp lại được binding; 12 bảng định lượng được so lại từng giá trị/support với nguồn. Những con số lý thuyết/quy ước hoặc lời văn không binding cần người hướng dẫn rà soát ngữ nghĩa. Không coi kiểm tra text là chứng nhận khoa học hay duyệt nộp của trường.']
    (OUT/'VALIDATION.md').write_text('\n'.join(rows)+'\n',encoding='utf-8')
    print(json.dumps({'status':report['status'],'checks_passed':sum(c['status']=='passed' for c in checks),'checks_total':len(checks)},ensure_ascii=False))
    require(report['status']=='passed','Thesis checks failed; see VALIDATION.json')


if __name__=='__main__':main()
