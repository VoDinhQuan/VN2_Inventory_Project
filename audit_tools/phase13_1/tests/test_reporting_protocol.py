from copy import deepcopy
import pytest
from audit_tools.phase13_1.contracts import EvidenceError
from audit_tools.phase13_1.reporting import render_report, verify_report
from audit_tools.phase13_1.protocol import verify_protocol


def test_severity_changes_update_header_summary_table_and_conclusion(tmp_path):
    one={'findings':[{'id':'A','severity':'High'},{'id':'B','severity':'Low'}],
         'severity_counts':{'Critical':0,'High':1,'Medium':0,'Low':1}}
    second=deepcopy(one);second['findings'][0]['severity']='Medium'
    second['severity_counts'].update(High=0,Medium=1)
    for number,register in enumerate([one,second]):
        out=tmp_path/str(number);out.mkdir()
        summary=render_report(out,register);verify_report(out,register,summary)
        assert summary['total']==2 and summary['severity_counts']==register['severity_counts']
    assert 'High=0' in (tmp_path/'1/finding_report.md').read_text(encoding='utf-8')


@pytest.mark.parametrize('severity',['SEVERE','',None])
def test_invalid_severity_rejected(tmp_path,severity):
    with pytest.raises(EvidenceError):render_report(tmp_path,{'findings':[{'id':'A','severity':severity}],'severity_counts':{}})


def test_protocol_support_and_no_order_tail():
    result=verify_protocol()
    assert result['horizon_target_support']=={'1':[117,154],'2':[118,155],'3':[119,156]}
    assert result['no_order_tail']==[155,156] and result['forecast_rows_per_pair']==114
    assert result['nested'][0]=={'c':116,'b':96,'hpo_origins':[72,80,88],'policy_origins':[96,113],'fit_cutoffs':[96,104,112]}
