"""Render the separate undergraduate draft from verified artifacts with explicit bindings."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.verify_graduation_final import REPRESENTATIVES, sha256


def vi(value: float, digits: int = 4, multiplier: float = 1.) -> str:
    if not math.isfinite(float(value)):
        return '—'
    return f'{value*multiplier:,.{digits}f}'.translate(str.maketrans(',.', '.,'))


def read_reference(ref: dict) -> float:
    """Resolve a scalar from an explicit JSON/CSV/XML origin; reject ambiguous rows."""
    path = (ROOT/ref['file']).resolve()
    path.relative_to(ROOT)
    if path.suffix == '.csv':
        frame = pd.read_csv(path)
        for column, value in ref.get('where', {}).items():
            frame = frame.loc[frame[column].eq(value)]
        if ref.get('row0'):
            frame = frame.iloc[:1]
        if len(frame) != 1:
            raise ValueError('Fact must have exactly one source row: '+str(ref))
        return float(frame.iloc[0][ref['column']])
    if path.suffix == '.xml':
        return float(sum(int(s.get(ref['field'], '0')) for s in ET.parse(path).getroot().iter('testsuite')))
    value = json.loads(path.read_text('utf-8'))
    if 'check' in ref:
        matches = [c for c in value['checks'] if c['name'] == ref['check']]
        if len(matches) != 1 or matches[0]['status'] != 'passed':
            raise ValueError('Missing successful source check: '+ref['check'])
        value = matches[0]['details']
    for key in ref['field'].split('.'):
        value = value[int(key)] if isinstance(value, list) else value[key]
    return float(value)


def render_template(template: str, replacements: dict[str, str]) -> tuple[str, list[dict]]:
    bindings = []
    def replace(match):
        token = match.group(1)
        if token not in replacements or not replacements[token]:
            raise ValueError('Unknown or empty report token: '+token)
        bindings.append({'token': token, 'rendered': replacements[token]})
        return replacements[token]
    rendered = re.sub(r'\{\{([A-Z]:[A-Za-z0-9_.-]+)\}\}', replace, template)
    if '{{' in rendered or '}}' in rendered:
        raise ValueError('Unresolved or malformed report token')
    return rendered, bindings


def legacy_reference(item: dict) -> dict:
    """Keep the old ledger selector semantics, especially the Sales row's week count."""
    ref = {'file': item['source']}
    if Path(item['source']).suffix != '.csv':
        return {**ref, 'field': item['selector']}
    if item['selector'] == 'Week0Sales.weeks':
        return {**ref, 'where': {'file': 'Week 0 - 2024-04-08 - Sales.csv'}, 'column': 'weeks'}
    if item['selector'].startswith('row0.'):
        return {**ref, 'row0': True, 'column': item['selector'].split('.', 1)[1]}
    raise ValueError('Unsupported original ledger selector: '+item['selector'])


def markdown_table(frame: pd.DataFrame, columns: list[tuple]) -> str:
    lines = ['| '+' | '.join(c[1] for c in columns)+' |', '| '+' | '.join('---' for _ in columns)+' |']
    for _, row in frame.iterrows():
        values = [str(row[c[0]]) if c[2] is None else vi(float(row[c[0]]), c[2], c[3]) for c in columns]
        lines.append('| '+' | '.join(values)+' |')
    return '\n'.join(lines)


def collect(audit: Path, qa_xml: Path, output: Path, destination: Path) -> tuple[dict, dict]:
    facts, replacements, tables = {}, {}, {}
    def fact(key, refs, digits=4, multiplier=1., operation='direct'):
        values = [read_reference(r) for r in refs]
        if operation == 'direct': value = values[0]
        elif operation == 'subtract': value = values[0]-values[1]
        elif operation == 'relative_reduction': value = 1-values[1]/values[0]
        else: raise ValueError('Unsupported fact operation')
        shown = vi(value, digits, multiplier)
        facts[key] = {'value': value, 'rendered': shown, 'digits': digits, 'multiplier': multiplier,
                      'operation': operation, 'references': refs,
                      'source_hashes': {r['file']: sha256(ROOT/r['file']) for r in refs}}
        replacements['F:'+key] = shown
    old = json.loads((ROOT/'reports/thesis/evidence_ledger.json').read_text('utf-8'))
    for key in ['hist.stores','hist.products','hist.pairs','hist.weeks','hist.observations','hist.sales','hist.zeros','hist.zero_pct','hist.false_flags','hist.false_pct','hist.zero_true','hist.missing']:
        item = old[key]
        ref = legacy_reference(item)
        digits = len(item['rendered'].split(',')[1]) if ',' in item['rendered'] else 0
        fact(key, [ref], digits, 100. if item['percentage'] else 1.)
        if not math.isclose(facts[key]['value'], float(item['value']), abs_tol=1e-12, rel_tol=0):
            raise ValueError('Resolved fact differs from original verified ledger: '+key)
    source = 'results/official_test/20261127T195727_7863611b/comparison.csv'
    def exp_ref(experiment, column):
        return {'file': source, 'where': {'experiment': experiment}, 'column': column}
    for experiment in REPRESENTATIVES:
        for column in ['score','holding_cost','shortage_cost','fill_rate','cost_reduction','MAE','RMSE','WAPE','Bias','average_inventory','n']:
            fact(experiment+'.'+column, [exp_ref(experiment, column)],
                 0 if column == 'n' else 1 if column in {'score','holding_cost','shortage_cost'} else 4,
                 100. if column in {'fill_rate','cost_reduction','WAPE'} else 1.)
    fact('lgbm.saving_eur', [exp_ref('EXP01','score'), exp_ref('EXP06S','score')], 1, operation='subtract')
    fact('lgbm.fill_gap_pp', [exp_ref('EXP01','fill_rate'), exp_ref('EXP06S','fill_rate')], 4, 100., 'subtract')
    fact('croston_lgbm.cost_gap', [exp_ref('EXP06S','score'), exp_ref('EXP03','score')], 1, operation='subtract')
    fact('scaling.lgbm.cost_gap', [exp_ref('EXP06','score'), exp_ref('EXP06S','score')], 1, operation='subtract')
    for family, field in [('lightgbm','num_leaves'), ('catboost','depth')]:
        fact(family+'.capacity', [{'file':'results/forecasting/selected_params.json','field':family+'.'+field}], 0)
        fact(family+'.learning_rate', [{'file':'results/forecasting/selected_params.json','field':family+'.learning_rate'}], 8)
    for name in ['tests','failures','errors','skipped']:
        fact('current.'+name, [{'file':qa_xml.relative_to(ROOT).as_posix(),'field':name}], 0)
    verification = audit/'verification.json'
    for key, check, field in [('current.bundles','historical_oof_and_all_model_metadata','training_bundles_checked'),
                              ('current.inference_rows','saved_final_model_inference','inference_rows'),
                              ('current.order_rows','metrics_scopes_and_order_formula','order_up_to_decisions_recomputed'),
                              ('current.ui_files','baseline_after_checks','website_files_unchanged')]:
        fact(key, [{'file':verification.relative_to(ROOT).as_posix(),'check':check,'field':field}], 0)
    for experiment in ['EXP01','EXP06S']:
        fact('dashboard.'+experiment+'.MAE', [{'file':(audit/'tables/dashboard_score_window.csv').relative_to(ROOT).as_posix(),
                                               'where':{'experiment_id':experiment},'column':'MAE'}], 4)
    columns = {
        'historical': [('model','Mô hình',None,1),('n','Số forecast',0,1),('MAE','MAE (đv)',4,1),('RMSE','RMSE (đv)',4,1),('WAPE','WAPE (%)',4,100),('Bias','Bias (đv)',4,1)],
        'official_forecast': [('experiment','EXP',None,1),('n','Số forecast',0,1),('MAE','MAE (đv)',4,1),('RMSE','RMSE (đv)',4,1),('WAPE','WAPE (%)',4,100),('Bias','Bias (đv)',4,1)],
        'inventory': [('experiment','EXP',None,1),('score','Total EUR',1,1),('holding_cost','Holding EUR',1,1),('shortage_cost','Shortage EUR',1,1),('fill_rate','Fill (%)',4,100),('average_inventory','TB tồn/cặp-tuần (đv)',4,1),('cost_reduction','Giảm cost (%)',4,100)],
        'dashboard': [('experiment_id','EXP',None,1),('n_forecast','Số forecast',0,1),('MAE','MAE (đv)',4,1),('RMSE','RMSE (đv)',4,1),('WAPE','WAPE (%)',4,100),('Bias','Bias (đv)',4,1)],
        'scaling': [('experiment','EXP',None,1),('forecast_model','Mô hình',None,1),('MAE','MAE pooled (đv)',4,1),('score','Total EUR',1,1),('fill_rate','Fill (%)',4,100)],
        'horizons': [('model','Mô hình',None,1),('horizon','H',0,1),('MAE','MAE (đv)',4,1),('RMSE','RMSE (đv)',4,1),('WAPE','WAPE (%)',4,100)],
    }
    files = {'historical':'historical_pooled.csv','official_forecast':'official_pooled.csv','inventory':'official_pooled.csv',
             'dashboard':'dashboard_score_window.csv','scaling':'scaling_ablation.csv','horizons':'historical_horizons.csv'}
    for key, filename in files.items():
        path = audit/'tables'/filename
        frame = pd.read_csv(path)
        text = markdown_table(frame, columns[key])
        tables[key] = {'source':path.relative_to(ROOT).as_posix(),'sha256':sha256(path),'columns':columns[key], 'rows':len(frame), 'rendered':text}
        replacements['T:'+key] = text
    weekly = pd.read_csv(audit/'tables/weekly_costs.csv').pivot(index='experiment', columns='Week', values='Cost').reset_index()
    cols = [('experiment','EXP',None,1)]+[(w,f'W{w} (EUR)',1,1) for w in range(1,9)]
    text = markdown_table(weekly, cols)
    tables['weekly'] = {'source':(audit/'tables/weekly_costs.csv').relative_to(ROOT).as_posix(),
                       'sha256':sha256(audit/'tables/weekly_costs.csv'),'columns':cols,'rows':len(weekly),'rendered':text}
    replacements['T:weekly'] = text
    return replacements, {'facts': facts, 'tables': tables}


def figures(audit: Path, output: Path, destination: Path) -> dict[str, str]:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    folder = output/'figures'
    folder.mkdir()
    frame = pd.read_csv(audit/'tables/official_pooled.csv')
    links = {}
    for key in ['cost_components','official_mae','cost_service']:
        fig, ax = plt.subplots(figsize=(8,4.5))
        if key == 'cost_components':
            ax.bar(frame.experiment, frame.holding_cost, label='Lưu kho', color='#2563EB')
            ax.bar(frame.experiment, frame.shortage_cost, bottom=frame.holding_cost, label='Thiếu hàng', color='#D97706')
            title='Chi phí lưu kho và thiếu hàng — Week 3–8'
            ax.set_ylabel('EUR');ax.legend(loc='upper left',bbox_to_anchor=(1.01,1))
        elif key == 'official_mae':
            ax.bar(frame.experiment, frame.MAE, color='#2563EB')
            title='MAE pooled — sáu origins × H1–H3'
            ax.set_ylabel('Đơn vị hàng')
        else:
            ax.scatter(frame.score, frame.fill_rate*100, color='#2563EB')
            for row in frame.itertuples():ax.annotate(row.experiment,(row.score,row.fill_rate*100),xytext=(4,4),textcoords='offset points')
            title='Đánh đổi chi phí và mức phục vụ — Week 3–8'
            ax.set_xlabel('Chi phí (EUR)');ax.set_ylabel('Fill Rate (%)');ax.set_ylim(0,100)
        ax.set_title(title);ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True)
        fig.tight_layout();path=folder/(key+'.png');fig.savefig(path,dpi=160);plt.close(fig)
        links['I:'+key]='!['+title+']('+Path(os.path.relpath(path,destination.parent)).as_posix()+')'
    return links


def main() -> None:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--audit',type=Path,required=True)
    parser.add_argument('--qa-xml',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--template',type=Path,required=True)
    parser.add_argument('--destination',type=Path,required=True)
    parser.add_argument('--verify-only',action='store_true')
    args=parser.parse_args()
    audit=(ROOT/args.audit).resolve();qa_xml=(ROOT/args.qa_xml).resolve()
    output=(ROOT/args.output).resolve();destination=(ROOT/args.destination).resolve()
    if json.loads((audit/'verification.json').read_text('utf-8'))['status']!='passed':
        raise ValueError('Cannot render claims from a failed audit')
    if args.verify_only:
        packet=json.loads((output/'bindings.json').read_text('utf-8'))
        for item in packet['facts'].values():
            for path,digest in item['source_hashes'].items():
                if sha256(ROOT/path)!=digest:raise ValueError('Report input changed: '+path)
        if sha256(destination)!=packet['document_sha256'] or sha256(ROOT/args.template)!=packet['template_sha256']:
            raise ValueError('Generated document/template differs from bindings')
        replacements,_=collect(audit,qa_xml,output,destination)
        replacements.update(packet['figure_links'])
        expected,_=render_template((ROOT/args.template).read_text('utf-8'),replacements)
        if destination.read_text('utf-8')!=expected:raise ValueError('Document numerical/text regeneration mismatch')
        print('Verified exact regeneration and all numeric/table bindings');return
    output.mkdir(parents=True,exist_ok=False)
    replacements,packet=collect(audit,qa_xml,output,destination)
    figure_links=figures(audit,output,destination);replacements.update(figure_links)
    template=(ROOT/args.template).read_text('utf-8')
    rendered,bindings=render_template(template,replacements)
    with destination.open('x',encoding='utf-8') as handle:handle.write(rendered)
    packet.update(bindings=bindings,document_sha256=sha256(destination),template_sha256=sha256(ROOT/args.template),
                  figure_links=figure_links,source_audit=audit.relative_to(ROOT).as_posix())
    (output/'bindings.json').write_text(json.dumps(packet,ensure_ascii=False,indent=2),encoding='utf-8')
    print('Rendered',len(bindings),'bindings;',len(packet['tables']),'tables;',len(figure_links),'real-data figures')


if __name__=='__main__':main()
