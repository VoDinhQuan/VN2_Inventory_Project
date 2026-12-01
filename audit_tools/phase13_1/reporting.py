"""Severity counts come from records, not copied prose or caller-supplied totals."""
from pathlib import Path
from .contracts import SCHEMA_VERSION, SEVERITIES, integer, obj, require, severity_counts
from .publication import safe_output, write_json


def render_report(folder: Path, register: dict) -> dict:
    safe_output(folder)
    obj(register, {'findings','severity_counts'}, 'finding register')
    counts = severity_counts(register['findings'])
    obj(register['severity_counts'],set(SEVERITIES),'severity counts')
    for value in register['severity_counts'].values(): integer(value,'severity count')
    require(counts == register['severity_counts'], 'Severity counts mismatch')
    summary = {'schema_version':SCHEMA_VERSION, 'total':sum(counts.values()), 'severity_counts':counts}
    write_json(folder/'finding_summary.json', summary)
    label = ', '.join(f'{s}={counts[s]}' for s in SEVERITIES)
    text = ['# Báo cáo finding register — phiên bản 13.1', '',
            f'Tổng findings: {summary["total"]}; {label}.', '',
            '| Severity | Count |', '|---|---:|',
            *[f'| {s} | {counts[s]} |' for s in SEVERITIES], '',
            'Các findings gốc được sao chép để kiểm chứng, không tự đóng hoặc đổi phân loại.', '',
            f'Kết luận về số lượng: tổng={summary["total"]}; {label}.', '']
    with (folder/'finding_report.md').open('x', encoding='utf-8') as handle:
        handle.write('\n'.join(text))
    return summary


def verify_report(folder: Path, register: dict, summary: dict) -> None:
    counts = severity_counts(register['findings'])
    require(summary.get('severity_counts') == counts and summary.get('total') == sum(counts.values()),
            'Report summary counts inconsistent')
    text = (folder/'finding_report.md').read_text(encoding='utf-8')
    for s in SEVERITIES:
        require(text.count(f'{s}={counts[s]}') == 2 and f'| {s} | {counts[s]} |' in text,
                'Markdown severity counts inconsistent')
    require(f'Tổng findings: {sum(counts.values())};' in text and f'tổng={sum(counts.values())};' in text,
            'Markdown finding total inconsistent')
