# Phase 9 — Báo cáo nghiệm thu phân tích hệ thống và database

Hoàn tất ngày 28/11/2026, Asia/Saigon. Chỉ thực hiện Phase 9; không chạy lại/tối ưu Official Test, không huấn luyện mô hình mới, không tạo dashboard hoặc đăng nhập. Căn cứ dữ liệu/source/artifacts Phase 1–8; không giả định có phỏng vấn doanh nghiệp.

## 1. Sản phẩm đã tạo

- [SRS](SRS.md): bài toán, stakeholders/actors, 7 business requirements, 13 functional và 10 non-functional requirements, business rules, traceability và giới hạn.
- [Use Case Specification](USE_CASE_SPECIFICATION.md): 7 use cases có actor/trigger/precondition/main/alternative/error/postcondition và liên kết code/tests.
- [System Architecture](SYSTEM_ARCHITECTURE.md): modular monolith, layers và entrypoints thực; phân biệt file pipelines với projection SQLite mới; local deployment/concurrency/backup contract.
- [Database Design](DATABASE_DESIGN.md): ERD/logical/physical schema, PK/FK/unique/check/index, temporal/grain/NULL conventions, normalization và denormalization có chủ đích.
- [9 sơ đồ Mermaid](diagrams/README.md): use case, 2 activity, 2 sequence, DFD context/level1, architecture, ERD; file `.mmd` là nguồn sửa chính. ERD relation entities đã đối chiếu tên SQL tables. Chưa chạy renderer Mermaid riêng, không tuyên bố đã kiểm thử xuất PNG/SVG của các sơ đồ này.
- `src/database.py`, `src/repositories/`, `database/schema.sql`, CLI init/import/verify và `tests/test_database.py` hoạt động thật. 22 STRICT tables, 3 views; PRAGMA inventory đầy đủ ở [physical_schema.md](../reports/database/physical_schema.md) và JSON, không có schema tài liệu khác code.

## 2. Dữ liệu đã nhập thật

Database: [database/vn2.sqlite3](../database/vn2.sqlite3), 702,697,472 bytes (670.14 MiB), SQLite 3.45.1 qua Python 3.11.9. SHA-256 sau import/verify: `3d2c374a32bc3bdbdc9f774a4e68f63b20607a8f97d0356e8f8a60d3c3e5d4c7`. DB không đưa vào Git; schema/code/checksums/reports giữ riêng. Không có secrets hoặc dữ liệu khách hàng.

| Table | Rows |
| --- | --- |
| Artifacts | 372 |
| ExperimentMetrics | 818 |
| Forecasts | 1502292 |
| ImportBatches | 1 |
| InventoryPipeline | 153344 |
| InventoryPolicies | 7 |
| InventoryStates | 76672 |
| ModelArtifacts | 165 |
| Models | 29 |
| Products | 297 |
| PurchaseOrders | 57504 |
| RawInitialStates | 599 |
| RunArtifacts | 6580 |
| RunModels | 36 |
| SimulationResults | 76672 |
| SimulationRuns | 35 |
| StockAvailability | 98835 |
| StoreProducts | 599 |
| Stores | 67 |
| WeeklySales | 98835 |
| Weeks | 167 |

SchemaInfo thêm 1 dòng ngoài counts fact/registry ở trên. WeeklySales và StockAvailability mỗi bảng **98.835** dòng = 94.043 historical + 4.792 official observations. Lịch sử có 157 tuần/276.648 đơn vị; test đã reveal có 8 tuần/13.970 đơn vị. Weeks có 167 mốc do thêm 2 tuần projection cuối pipeline; không có nhu cầu giả cho những tuần đó.

Forecasts **1.502.292** dòng = 172.512 official point + 32.346 official shared quantile + 546.288 Phase5 OOF + 751.146 Phase6 OOF. Không nhân bản raw từ các snapshot cumulative; không tự sinh cặp ngoài 599 cặp thật. Zero/False/NULL giữ riêng; historical dataset hiện tại không missing nhưng schema/query/unit test có kiểm tra missing.

35 runs = 16 official experiments + 8 baseline OOF + 11 ML/quantile OOF. 29 model registry entries phân biệt algorithm/final/rolling_oof; 165 model artifacts = 33 final + 132 rolling bundles. Những model chạy cùng thuật toán/cấu hình có thể chia sẻ registry ID, nhưng từng run có context/policy/origin riêng. 57.504 order lines = 96 submission files ×599 cặp; các quantity=0 vẫn giữ nguyên. Không có đơn mới Week7–8. Các dòng này chỉ là simulated purchase orders.

Phase7 policy validation và Phase8 ablation/sensitivity được catalogue bằng path/hash trong Artifacts/RunArtifacts; không nhập chúng như official SimulationResults. Historical quantile raw/rearranged forecasts đã nhập, bảng calibration/residual/SHAP vẫn là artifacts có checksum; không tuyên bố mọi report/plot đã chuyển thành relational fact. EXP08N không có q artifact riêng nên không bịa q outputs cho scenario thiếu flags.

## 3. Kết quả đối soát

Batch `phase9:95e8cf60763568a0d7ac2aba624ad6576c5e33b45bb35e920889303b81ea506c`; input fingerprint `95e8cf60763568a0d7ac2aba624ad6576c5e33b45bb35e920889303b81ea506c`. Import chạy với `--include-validation`, đọc metadata bundles local đáng tin cậy, không fit/predict/replay. Reference và toàn bộ 372 input artifacts không đổi checksum trước/sau.

- Đối chiếu từng SP/week/value của raw observations với dataset và reveal; Master và toàn bộ 10 trường initial state khớp nguồn. Placeholder initial không bị áp công thức cân bằng kho tuần mô phỏng.
- Official point forecasts, shared quantiles và OOF predictions/raw quantiles/fit cutoffs khớp artifacts; không gán final weights cho historical OOF.
- Per-SKU-week generated results và tồn/cumulative/pipeline khớp; conservation, served=min(start,demand), rate×units và lost sales checks đạt.
- 96 submissions khớp từng dòng và đúng thứ tự template; order leadtime/decision window kiểm tra, recorded time từ journal, origin/date riêng. generated_at official là timestamp commit batch quyết định, không bịa inference timestamp từng dòng; OOF timestamp không có thì NULL.
- Cost summaries khớp comparison CSV; **512** MAE/RMSE/WAPE/Bias values được tính lại từ SQL, max absolute difference **8.88e-16** (tolerance 1e-8). Các metric còn lại lưu đúng CSV và nguồn/scope/unit, không tuyên bố đã độc lập tính lại mọi metric.
- `PRAGMA integrity_check=ok`, foreign_key_check=0 violations. Đã kiểm tra context primary/auxiliary và flags cutoff của scenario frozen_week0.

Bảng cost từ SQL dưới đây là kiểm chứng lại phép lưu/aggregate, **không phải thực nghiệm Official Test mới**. Score window từ SimulationRuns vẫn Week3–8, setup không cộng vào score; các kết luận trade-off và prior exposure của Phase8 giữ nguyên.

| EXP | total_cost | holding_cost | shortage_cost | fill_rate |
| --- | --- | --- | --- | --- |
| EXP01 | 4334.0000 | 3256.0000 | 1078.0000 | 0.8975 |
| EXP02 | 4085.4000 | 2448.4000 | 1637.0000 | 0.8443 |
| EXP03 | 4012.4000 | 1939.4000 | 2073.0000 | 0.8029 |
| EXP03B | 4045.2000 | 1737.2000 | 2308.0000 | 0.7805 |
| EXP04 | 4824.6000 | 2307.6000 | 2517.0000 | 0.7607 |
| EXP04S | 4110.2000 | 1747.2000 | 2363.0000 | 0.7753 |
| EXP05 | 4715.8000 | 2065.8000 | 2650.0000 | 0.7480 |
| EXP05MS | 4296.2000 | 1564.2000 | 2732.0000 | 0.7402 |
| EXP05S | 4290.0000 | 1519.0000 | 2771.0000 | 0.7365 |
| EXP06 | 4853.6000 | 2338.6000 | 2515.0000 | 0.7608 |
| EXP06S | 4065.0000 | 1780.0000 | 2285.0000 | 0.7827 |
| EXP07 | 4853.6000 | 2338.6000 | 2515.0000 | 0.7608 |
| EXP08 | 4750.6000 | 3050.6000 | 1700.0000 | 0.8383 |
| EXP08N | 4749.4000 | 3050.4000 | 1699.0000 | 0.8384 |
| EXP10 | 4393.4000 | 2601.4000 | 1792.0000 | 0.8296 |
| EXP11 | 4940.8000 | 3365.8000 | 1575.0000 | 0.8502 |

## 4. Tests, runtime và lỗi đã sửa

Full suite: **160 passed, 0 failed, 0 skipped**, 3 deprecation warnings cũ, 114.18 giây theo JUnit suite. Gồm 142 test trước và 18 database tests: constraint/duplicate/calendar/model-policy context, cutoff/future flags, NULL khác zero, readonly, SQL literal injection, version/path, inventory position tính tay (5+2+3=10), initial exception, real import/idempotence và injected rollback.

Tested CLI init → import thật → read-only verifier → import lặp lại. Import hoàn chỉnh 205.69 giây; verifier độc lập 56.85 giây; idempotent check 54.46 giây. Các bước kiểm tra toàn DB và hash có chi phí, không coi idempotence là bỏ qua validation hoặc gọi đây là SLA production. Timing trên cùng máy, có giai đoạn chạy đồng thời với tests/verifier, không là benchmark concurrency chuẩn.

Trong phát triển đã sửa các lỗi adapter được kiểm tra trên dữ liệu thật: cột lượng đơn actual tên Orders (không giả định luôn 0); metric Phase6 chứa bản sao baseline nên dùng canonical Phase5 context; format fit cutoff chuẩn hóa thành business date; SQL binding dùng params keyword; so sánh SQL NULL với pandas NaN trong prediction_raw chỉ chuẩn hóa representation của phép kiểm tra, không điền giá trị dự báo. Các import lỗi rollback batch/facts; không sửa artifacts để ép đối soát đạt. Unit test injected failure chứng minh không có dữ liệu dở còn lại.

## 5. Cách chạy và kiểm tra

```powershell
.venv\Scripts\python.exe scripts/init_database.py
.venv\Scripts\python.exe scripts/import_results.py --include-validation
.venv\Scripts\python.exe scripts/verify_database.py
.venv\Scripts\python.exe -m pytest -q --junitxml=reports/database/full_tests.xml
```

`--db`/`VN2_DB_PATH` đổi DB, relative path theo project root. Cùng fingerprint idempotent; input/options/schema khác phải dùng DB mới hoặc migration rõ ràng, không có force overwrite. Database projection v1 chưa có incremental append nhiều source snapshots. Reader mở `connect(readonly=True)`; observations mặc định historical và as-of, explicit opt-in để đọc test chỉ cho evaluation.

## 6. Giới hạn và điểm dừng

Không có web/dashboard/API/auth/RBAC, không ERP/payment/customer hoặc workflow phê duyệt/gửi đơn thật. Actor chỉ là vai trò nghiệp vụ, không phải account. SQLite repository chưa thay input của training/runner; file pipelines giữ nguyên. Một writer/WAL phù hợp local; chưa kiểm chứng multi-server, HA, restore tự động hoặc performance production. DB lưu nhiều kết quả OOF/index, lớn hơn raw đáng kể; khi mở rộng nhiều snapshots cần đánh giá numeric surrogate keys/index/storage, chưa triển khai trong phase này. Direct SQL của chủ file có thể bypass API gate; opt-in không là quyền bảo mật. Không có global optimum hoặc test độc lập mới; không thay model/policy theo kết quả test.

**Phase 9 hoàn tất và dừng trước Phase 10.**
