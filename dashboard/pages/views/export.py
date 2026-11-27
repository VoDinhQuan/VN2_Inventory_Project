import json
from pathlib import Path
import streamlit as st
from src.config import ROOT
from dashboard.services import data
from dashboard.components.common import context,table
from dashboard.utils.exports import report_zip

stamp,scope=context()
st.caption('Xuất dữ liệu trong phạm vi đã chọn kèm provenance. Đây là báo cáo nghiên cứu/simulation, không phải báo cáo tồn kho realtime.')
meta=data.run(stamp,scope['run_id'])
comparison=data.comparison(stamp,scope)
inventory=data.select(data.results(stamp),scope);inventory=inventory.loc[inventory.run_id.eq(scope['run_id'])]
forecasts=data.select(data.forecasts(stamp,scope['run_id']),scope,'target_week')
manifest={'application':'Retail Inventory Intelligence — VN2','data_kind':'observed sales + generated forecasts + simulated inventory',
    'run_id':meta['run_id'],'model_id':meta['primary_model_id'],'policy_id':meta['policy_id'],'filter':scope,
    'score_start':meta['score_start'],'score_end':meta['score_end'],'source_manifest_sha256':meta['manifest_sha256'],
    'forecast_origins':sorted(forecasts.forecast_origin.dt.strftime('%Y-%m-%d').unique().tolist()),
    'flags_mode':meta['flags_mode'],'git_commit_experiment':meta['git_commit'],
    'disclosure':'Official Test already observed; no retraining or selection from dashboard. Phase8 technical rerun retained and documented.'}
package=report_zip({'comparison_filtered':comparison,'inventory_simulated_filtered':inventory,'forecasts_filtered':forecasts},manifest)
st.download_button('Tải gói báo cáo và provenance',package,'VN2_decision_report.zip','application/zip',key='export_report',width='stretch')
st.download_button('Tải provenance JSON',json.dumps(manifest,ensure_ascii=False,indent=2),'VN2_provenance.json','application/json',key='export_manifest')
st.subheader('Hướng dẫn và phạm vi hệ thống')
manual=ROOT/'docs/USER_MANUAL.md'
if manual.exists():st.download_button('Tải hướng dẫn sử dụng tiếng Việt',manual.read_bytes(),'VN2_USER_MANUAL.md','text/markdown',key='manual_download')
st.markdown('''Ứng dụng local hỗ trợ đọc dữ liệu, dự báo đã lưu, đề xuất đặt hàng có giải thích và mô phỏng lịch sử.

- Các bộ lọc chung áp dụng Store–Product và khoảng tuần; cost giữ score window, phân tích nhu cầu chỉ dùng historical.
- Forecast origin là tuần gần nhất đã biết. Actual sau origin chỉ để hậu kiểm.
- Submission ở trang Đề xuất luôn gồm toàn bộ template; bảng phân tích có thể lọc subset.
- What-if dùng historical MA26 và warm-up; không thay đổi Official Test hoặc model/policy đã khóa.
- Không có ERP, thanh toán, khách hàng, đăng nhập/RBAC hoặc đơn mua hàng thật.
''')
with st.expander('Provenance thực nghiệm và giới hạn nghiên cứu'):
    st.json(manifest)
    st.caption('Test VN2 ngắn; cost thấp có thể làm fill rate giảm. Có prior test exposure và technical rerun Phase8 đã công khai; không tuyên bố kiểm thử hoàn toàn chưa phơi lộ hoặc global optimum.')
