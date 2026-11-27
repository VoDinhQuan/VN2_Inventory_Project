"""Build a factual Vietnamese handover report from executed Phase9 checks."""
from pathlib import Path
import json
import xml.etree.ElementTree as ET
import pandas as pd

ROOT=Path(__file__).resolve().parents[2]
report=ROOT/'reports/database'
audit=json.loads((report/'import_validation.json').read_text(encoding='utf-8'))
verified=json.loads((report/'verification.json').read_text(encoding='utf-8'))
repeated=json.loads((report/'idempotence.json').read_text(encoding='utf-8'))
suite=ET.parse(report/'full_tests.xml').getroot().find('testsuite')
assert suite is not None and int(suite.attrib['tests'])==160
assert all(int(suite.attrib.get(k,0))==0 for k in ['failures','errors','skipped'])
assert audit['status']==verified['status']=='passed' and repeated['idempotent_reuse']
counts=audit['counts']
costs=pd.read_csv(report/'run_costs.csv')
def table(frame):
    def fmt(v):return f'{v:.4f}' if isinstance(v,float) else str(v)
    return '| '+' | '.join(frame.columns)+' |\n| '+' | '.join(['---']*len(frame.columns))+' |\n'+'\n'.join('| '+' | '.join(fmt(v) for v in row)+' |' for row in frame.itertuples(index=False,name=None))
brief=costs.copy();brief['EXP']=brief.run_id.str.rsplit('/',n=1).str[-1]
brief=brief[['EXP','total_cost','holding_cost','shortage_cost','fill_rate']]
text=f'''# Phase 9 — Báo cáo nghiệm thu phân tích hệ thống và database

Hoàn tất ngày 28/11/2026, Asia/Saigon. Chỉ thực hiện Phase 9; không chạy lại/tối ưu Official Test, không huấn luyện mô hình mới, không tạo dashboard hoặc đăng nhập. Căn cứ dữ liệu/source/artifacts Phase 1–8; không giả định có phỏng vấn doanh nghiệp.

## 1. Sản phẩm đã tạo

- [SRS](SRS.md): bài toán, stakeholders/actors, 7 business requirements, 13 functional và 10 non-functional requirements, business rules, traceability và giới hạn.
- [Use Case Specification](USE_CASE_SPECIFICATION.md): 7 use cases có actor/trigger/precondition/main/alternative/error/postcondition và liên kết code/tests.
- [System Architecture](SYSTEM_ARCHITECTURE.md): modular monolith, layers và entrypoints thực; phân biệt file pipelines với projection SQLite mới; local deployment/concurrency/backup contract.
- [Database Design](DATABASE_DESIGN.md): ERD/logical/physical schema, PK/FK/unique/check/index, temporal/grain/NULL conventions, normalization và denormalization có chủ đích.
- [9 sơ đồ Mermaid](diagrams/README.md): use case, 2 activity, 2 sequence, DFD context/level1, architecture, ERD; file `.mmd` là nguồn sửa chính. ERD relation entities đã đối chiếu tên SQL tables. Chưa chạy renderer Mermaid riêng, không tuyên bố đã kiểm thử xuất PNG/SVG của các sơ đồ này.
- `src/database.py`, `src/repositories/`, `database/schema.sql`, CLI init/import/verify và `tests/test_database.py` hoạt động thật. 22 STRICT tables, 3 views; PRAGMA inventory đầy đủ ở [physical_schema.md](../reports/database/physical_schema.md) và JSON, không có schema tài liệu khác code.

## 2. Dữ liệu đã nhập thật

Database: [database/vn2.sqlite3](../database/vn2.sqlite3), {verified['database_bytes']:,} bytes ({verified['database_bytes']/1024**2:.2f} MiB), SQLite 3.45.1 qua Python 3.11.9. SHA-256 sau import/verify: `{verified['database_sha256']}`. DB không đưa vào Git; schema/code/checksums/reports giữ riêng. Không có secrets hoặc dữ liệu khách hàng.

{table(pd.DataFrame([{'Table':k,'Rows':v} for k,v in counts.items()]))}

SchemaInfo thêm 1 dòng ngoài counts fact/registry ở trên. WeeklySales và StockAvailability mỗi bảng **98.835** dòng = 94.043 historical + 4.792 official observations. Lịch sử có 157 tuần/276.648 đơn vị; test đã reveal có 8 tuần/13.970 đơn vị. Weeks có 167 mốc do thêm 2 tuần projection cuối pipeline; không có nhu cầu giả cho những tuần đó.

Forecasts **1.502.292** dòng = 172.512 official point + 32.346 official shared quantile + 546.288 Phase5 OOF + 751.146 Phase6 OOF. Không nhân bản raw từ các snapshot cumulative; không tự sinh cặp ngoài 599 cặp thật. Zero/False/NULL giữ riêng; historical dataset hiện tại không missing nhưng schema/query/unit test có kiểm tra missing.

35 runs = 16 official experiments + 8 baseline OOF + 11 ML/quantile OOF. 29 model registry entries phân biệt algorithm/final/rolling_oof; 165 model artifacts = 33 final + 132 rolling bundles. Những model chạy cùng thuật toán/cấu hình có thể chia sẻ registry ID, nhưng từng run có context/policy/origin riêng. 57.504 order lines = 96 submission files ×599 cặp; các quantity=0 vẫn giữ nguyên. Không có đơn mới Week7–8. Các dòng này chỉ là simulated purchase orders.

Phase7 policy validation và Phase8 ablation/sensitivity được catalogue bằng path/hash trong Artifacts/RunArtifacts; không nhập chúng như official SimulationResults. Historical quantile raw/rearranged forecasts đã nhập, bảng calibration/residual/SHAP vẫn là artifacts có checksum; không tuyên bố mọi report/plot đã chuyển thành relational fact. EXP08N không có q artifact riêng nên không bịa q outputs cho scenario thiếu flags.

## 3. Kết quả đối soát

Batch `{audit['batch_id']}`; input fingerprint `{audit['fingerprint']}`. Import chạy với `--include-validation`, đọc metadata bundles local đáng tin cậy, không fit/predict/replay. Reference và toàn bộ {audit['input_artifacts']} input artifacts không đổi checksum trước/sau.

- Đối chiếu từng SP/week/value của raw observations với dataset và reveal; Master và toàn bộ 10 trường initial state khớp nguồn. Placeholder initial không bị áp công thức cân bằng kho tuần mô phỏng.
- Official point forecasts, shared quantiles và OOF predictions/raw quantiles/fit cutoffs khớp artifacts; không gán final weights cho historical OOF.
- Per-SKU-week generated results và tồn/cumulative/pipeline khớp; conservation, served=min(start,demand), rate×units và lost sales checks đạt.
- 96 submissions khớp từng dòng và đúng thứ tự template; order leadtime/decision window kiểm tra, recorded time từ journal, origin/date riêng. generated_at official là timestamp commit batch quyết định, không bịa inference timestamp từng dòng; OOF timestamp không có thì NULL.
- Cost summaries khớp comparison CSV; **512** MAE/RMSE/WAPE/Bias values được tính lại từ SQL, max absolute difference **{audit['max_metric_abs_difference']:.3g}** (tolerance 1e-8). Các metric còn lại lưu đúng CSV và nguồn/scope/unit, không tuyên bố đã độc lập tính lại mọi metric.
- `PRAGMA integrity_check=ok`, foreign_key_check=0 violations. Đã kiểm tra context primary/auxiliary và flags cutoff của scenario frozen_week0.

Bảng cost từ SQL dưới đây là kiểm chứng lại phép lưu/aggregate, **không phải thực nghiệm Official Test mới**. Score window từ SimulationRuns vẫn Week3–8, setup không cộng vào score; các kết luận trade-off và prior exposure của Phase8 giữ nguyên.

{table(brief)}

## 4. Tests, runtime và lỗi đã sửa

Full suite: **160 passed, 0 failed, 0 skipped**, 3 deprecation warnings cũ, {float(suite.attrib['time']):.2f} giây theo JUnit suite. Gồm 142 test trước và 18 database tests: constraint/duplicate/calendar/model-policy context, cutoff/future flags, NULL khác zero, readonly, SQL literal injection, version/path, inventory position tính tay (5+2+3=10), initial exception, real import/idempotence và injected rollback.

Tested CLI init → import thật → read-only verifier → import lặp lại. Import hoàn chỉnh {audit['cli_runtime_seconds']:.2f} giây; verifier độc lập {verified['runtime_seconds']:.2f} giây; idempotent check {repeated['cli_runtime_seconds']:.2f} giây. Các bước kiểm tra toàn DB và hash có chi phí, không coi idempotence là bỏ qua validation hoặc gọi đây là SLA production. Timing trên cùng máy, có giai đoạn chạy đồng thời với tests/verifier, không là benchmark concurrency chuẩn.

Trong phát triển đã sửa các lỗi adapter được kiểm tra trên dữ liệu thật: cột lượng đơn actual tên Orders (không giả định luôn 0); metric Phase6 chứa bản sao baseline nên dùng canonical Phase5 context; format fit cutoff chuẩn hóa thành business date; SQL binding dùng params keyword; so sánh SQL NULL với pandas NaN trong prediction_raw chỉ chuẩn hóa representation của phép kiểm tra, không điền giá trị dự báo. Các import lỗi rollback batch/facts; không sửa artifacts để ép đối soát đạt. Unit test injected failure chứng minh không có dữ liệu dở còn lại.

## 5. Cách chạy và kiểm tra

```powershell
.venv\\Scripts\\python.exe scripts/init_database.py
.venv\\Scripts\\python.exe scripts/import_results.py --include-validation
.venv\\Scripts\\python.exe scripts/verify_database.py
.venv\\Scripts\\python.exe -m pytest -q --junitxml=reports/database/full_tests.xml
```

`--db`/`VN2_DB_PATH` đổi DB, relative path theo project root. Cùng fingerprint idempotent; input/options/schema khác phải dùng DB mới hoặc migration rõ ràng, không có force overwrite. Database projection v1 chưa có incremental append nhiều source snapshots. Reader mở `connect(readonly=True)`; observations mặc định historical và as-of, explicit opt-in để đọc test chỉ cho evaluation.

## 6. Giới hạn và điểm dừng

Không có web/dashboard/API/auth/RBAC, không ERP/payment/customer hoặc workflow phê duyệt/gửi đơn thật. Actor chỉ là vai trò nghiệp vụ, không phải account. SQLite repository chưa thay input của training/runner; file pipelines giữ nguyên. Một writer/WAL phù hợp local; chưa kiểm chứng multi-server, HA, restore tự động hoặc performance production. DB lưu nhiều kết quả OOF/index, lớn hơn raw đáng kể; khi mở rộng nhiều snapshots cần đánh giá numeric surrogate keys/index/storage, chưa triển khai trong phase này. Direct SQL của chủ file có thể bypass API gate; opt-in không là quyền bảo mật. Không có global optimum hoặc test độc lập mới; không thay model/policy theo kết quả test.

**Phase 9 hoàn tất và dừng trước Phase 10.**
'''
(ROOT/'docs/PHASE9_REPORT.md').write_text(text,encoding='utf-8')
print('Wrote docs/PHASE9_REPORT.md from actual import, independent verification and JUnit evidence.')
