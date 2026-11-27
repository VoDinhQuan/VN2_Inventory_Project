# Đặc tả yêu cầu phần mềm — VN2 Inventory Decision Support

Phiên bản 1, Phase 9, 28/11/2026. Căn cứ: schema CSV đã audit, source Phase 1–8, `EXPERIMENT_PROTOCOL.md`, `FEATURE_DICTIONARY.md`, `INVENTORY_SIMULATION.md`, `EXPERIMENT_RESULTS.md`; không giả định đã phỏng vấn doanh nghiệp ẩn danh.

## 1. Bài toán và phạm vi nghiệp vụ

Nhà lập kế hoạch cần quyết định số đơn vị đặt cho từng cặp cửa hàng–sản phẩm khi nhu cầu gián đoạn, hàng về chậm và dữ liệu bán có thể bị giới hạn bởi stockout. Quyết định phải cân bằng chi phí giữ tồn với mất bán hàng, truy vết được thông tin đã biết tại thời điểm dự báo và so sánh cùng điều kiện. Dự báo điểm tốt không bảo đảm chi phí thấp nhất: kết quả Phase 8 đã thể hiện đánh đổi cost–fill rate.

Hệ thống hỗ trợ nghiên cứu/lập kế hoạch ở grain Store–Product–tuần: audit/load, preprocessing causal, dự báo H1–H3, mô phỏng lost sales, chính sách tồn kho, xuất đơn mô phỏng, đánh giá và tra cứu kết quả. Quy mô thực: 67 cửa hàng, 297 sản phẩm, 599 cặp có thật, 157 tuần lịch sử và 8 tuần Official Test. Không tạo tích Descartes; không có giá bán nên không tính doanh thu/lợi nhuận giả.

Ngoài phạm vi: ERP, nhập/xuất kho giao dịch thực, nhà cung cấp và cam kết giao hàng, thanh toán, khách hàng, xác định danh tính nhà bán lẻ, đăng nhập/RBAC, dashboard/web/API, đặt hàng thương mại tự động. Các PurchaseOrders là các dòng quyết định **simulated**, không phải chứng từ mua hàng đã gửi. Không thêm chức năng chỉ để làm sơ đồ đầy hơn.

## 2. Stakeholders và actors

| Vai trò nghiệp vụ | Nhu cầu | Actor tương tác hiện có |
|---|---|---|
| Người lập kế hoạch tồn kho | Xem forecast, pipeline, số lượng đơn và trade-off | Analyst chạy CLI/đọc repositories bằng Python |
| Người phân tích dữ liệu/ML | Đảm bảo cutoff, chất lượng dữ liệu, so mô hình công bằng | Analyst chạy scripts audit/training/evaluation |
| Người vận hành đồ án | Khởi tạo/import, phát hiện lỗi, lưu provenance | Operator chạy CLI và tests |
| Giảng viên/người phản biện | Tái kiểm chứng số liệu, nguồn, giới hạn | Reviewer đọc tài liệu/CSV hoặc kết nối SQLite read-only |
| Người ra quyết định kinh doanh (stakeholder giả định) | Đánh đổi service với cost | Không có workflow phê duyệt điện tử ở phiên bản hiện tại |

Các actor là vai trò sử dụng, **không** là các tài khoản/quyền đã triển khai. Một người có thể đảm nhận nhiều vai trò. Filesystem và người sở hữu máy chịu trách nhiệm truy cập local; opt-in test là rào chắn sử dụng khoa học, không phải cơ chế bảo mật.

## 3. Business requirements

| ID | Yêu cầu | Tiêu chí nghiệp vụ |
|---|---|---|
| BR01 | Bảo toàn dữ liệu quan sát và toàn bộ cặp thực | Không impute raw, không đổi zero thành missing hoặc loại SKU khó |
| BR02 | Quyết định theo thông tin đã biết | Forecast origin/target/horizon rõ; không future flags/targets |
| BR03 | Quản lý tồn có lead time | Position gồm on-hand và pipeline; lost sales không thành backlog |
| BR04 | So sánh cùng điều kiện | Chung demand/initial state/cost/window; setup tách score |
| BR05 | Giải thích và tái kiểm chứng | Truy được run → model/policy/config → artifact/checksum |
| BR06 | Báo cáo trung thực | Giữ các kết quả xấu, service trade-off và prior test exposure |
| BR07 | Giới hạn chức năng theo bằng chứng | Không mở rộng ERP/auth/web hoặc Monte Carlo chưa có |

## 4. Functional requirements và truy vết

Trạng thái “có” là code/CLI thực sự hiện hữu; không ngụ ý đã có UI. Tài liệu use case ghi điều kiện và các luồng lỗi.

| ID | Chức năng | Thực thi | Use case / kiểm chứng |
|---|---|---|---|
| FR01 | Load/validate schema, khóa, calendar và missing | `data_loader.py`, `data_audit.py` | UC01; `test_data_loader`, `test_data_integrity` |
| FR02 | Tra cứu lịch sử as-of, tách test và che cờ chưa biết | `ObservationRepository.history`, `initial_state` | UC03; `test_missing_zero_and_false_remain_distinct`, leakage tests |
| FR03 | Preprocess/feature H1–H3 cùng logic train–inference | `feature_pipeline.py`, `targets.py` | UC04; `test_features_leakage`, `test_target_alignment` |
| FR04 | Huấn luyện baselines/ML/quantile, registry và OOF | `train_models.py`, `run_baselines.py`, `model_registry.py` | UC04; `test_forecasting`, `test_model_inference` |
| FR05 | Policy tính đơn nguyên không âm có pipeline | `policies`, `inventory_state.py` | UC05; `test_inventory_policies`, `test_lead_time` |
| FR06 | Simulator lost sales và parity official | `inventory_engine.py`, `official_adapter.py` | UC05; `test_official_parity`, `test_inventory_engine` |
| FR07 | Xuất submission đúng template | `submission.py`; DB trả thứ tự bằng `ExperimentRepository.orders` | UC05/UC07; `test_submission`, `test_real_import_values_costs_and_idempotence` |
| FR08 | Freeze manifest và decisions trước reveal | `experiment_tracking.py`, `run_official_test.py` | UC05; `test_final_experiments`, importer journal checks |
| FR09 | Khởi tạo SQLite, FK/check/index/schema version | `database.py`, `schema.sql`, `init_database.py` | UC02; constraint/version/readonly tests |
| FR10 | Import atomic, idempotent, bảo toàn lineage | `repositories/importer.py`, `import_results.py` | UC02; rollback/real import tests, report đối soát |
| FR11 | Tra cứu cost/forecast/order/position theo run | `ExperimentRepository` và SQL views | UC06/UC07; expected position=10, cost reconciliation |
| FR12 | Metric theo horizon và phân biệt official/historical/what-if | `metrics.py`, scripts evaluation, `ExperimentMetrics` | UC06; SQL recomputation MAE/RMSE/WAPE/Bias |
| FR13 | Lưu checksum/path/model version/fit cutoff | Artifacts, ModelArtifacts, RunModels, manifest | UC02/UC06; input before/after hash verification |

SQLite Phase 9 là **projection hậu nghiệm để truy xuất**; pipeline forecasting/simulator hiện hữu vẫn đọc artifacts qua lớp cũ. Không tuyên bố các pipeline đã chuyển sang đọc database. Historical OOF được nhập với `--include-validation`; final weights và rolling bundles có version_scope khác nhau. Phase 7, ablation và sensitivity được catalogue theo artifact/checksum, không chuyển mọi bảng thành cùng kiểu official score.

## 5. Business rules

- R01: raw units NULL là thiếu, 0 là có quan sát bằng 0; in_stock NULL/0/1 tương ứng unknown/False/True. False chỉ nghi ngờ censoring, không cho biết lượng cầu mất. Estimated demand khác observed sales và true demand.
- R02: business date là thứ Hai của tuần; origin là tuần hoàn tất mới nhất đã biết, target=origin+7×h ngày. Decision Week k có origin Week k−1, đơn tới Week k+2 khi L=2, tức H3. Timestamp recorded_at là giờ máy thực chạy, không phải ngày nghiệp vụ 2024.
- R03: training labels không vượt fit cutoff; fit cutoff và flags cutoff không vượt origin. Phân nhóm/scaling dùng past-only; database giữ cutoff, không thay thế leakage tests của pipeline.
- R04: official score chỉ Week 3–8; setup Week 1–2 riêng; Week 7–8 không có quyết định đặt mới. Holding=0,2 EUR/đơn vị tồn cuối, shortage=1 EUR/đơn vị lost. Không có backorder.
- R05: raw initial state chứa placeholder Start/Sales=0 nhưng End>0; giữ nguyên, không áp cân bằng tuần mô phỏng lên snapshot nguồn. Không phân bổ snapshot vào mọi tuần lịch sử.
- R06: 599 cặp từ Master/template; primary key ghép. Hierarchy là mã ẩn danh được kiểm tra, không tạo nhãn tên thật. Không suy rộng quan hệ chưa có trong dữ liệu.
- R07: mỗi experiment có run_id riêng dưới source_run_id; run liên kết primary model/policy và auxiliary quantile nếu có. Cùng forecast có thể được dùng bởi các policy khác nhau; không coi chúng là các mẫu độc lập.
- R08: import không sửa artifacts, không replay/retrain hoặc thay selection. Lần chạy aborted không được nhập như completed. Thay input/options/schema cần DB mới hoặc migration rõ ràng, không tự ghi đè.
- R09: q=-1 chỉ là mã kỹ thuật “point/not applicable” để unique key không chứa NULL; không phải quantile âm. Horizon metric 0 là pooled/not applicable; forecast horizon chỉ 1–3.
- R10: các tuần projection sau Week 8 chỉ để biểu diễn terminal pipeline; không có quan sát/test demand giả cho những tuần đó.

## 6. Non-functional requirements

| ID | Yêu cầu/đích | Cách kiểm chứng hoặc giới hạn |
|---|---|---|
| NFR01 Correctness | FK bật trên mọi connection; integrity_check=ok; đối soát từng khóa/giá trị | Unit/integration tests và `reports/database/` |
| NFR02 Reproducibility | Schema version/hash, import fingerprint, input SHA-256, model config/fit cutoff | ImportBatches/Artifacts/ModelArtifacts; không cam kết bitwise prediction trên mọi phần cứng |
| NFR03 Atomicity | Một import thất bại không để lại fact/batch dở | BEGIN IMMEDIATE, rollback test; schema rỗng có thể đã được tạo hợp lệ |
| NFR04 Temporal integrity | Query history mặc định không có test; nguồn cờ không vượt origin | Explicit evaluation opt-in, SQL checks và perturbation tests |
| NFR05 Performance | Phù hợp local 599 chuỗi; bulk inserts/indexes, không load model blob từ SQL | Đo runtime/DB size tại nghiệm thu, không hứa SLA production |
| NFR06 Concurrency | Một writer, nhiều reader; WAL và busy_timeout 30 giây | Import giữ transaction; không có HA/multi-server |
| NFR07 Maintainability | Tách layers, pathlib/env, parameter binding, schema có thể đọc | `VN2_DB_PATH`, `--db`, test suite; migrations ngoài version1 cần triển khai riêng |
| NFR08 Security/privacy | Không secrets/tài khoản/nhận dạng; reader có mode=ro | Không tải pickle không rõ nguồn; chỉ local trusted bundles; SQL test injection literal |
| NFR09 Usability | Tài liệu tiếng Việt, lỗi CLI rõ ràng, schema có đơn vị/scope | CLI có --help; Mermaid source sửa được, chưa có dashboard |
| NFR10 Honesty | Phân biệt requirement/implementation/limitation | SRS, Phase8 exposure notes, Phase9 report; không fake KPI hoặc kết quả chưa chạy |

## 7. Nghiệm thu và hạn chế

Kiểm tra đủ chức năng Phase 9 bằng DB import thật, tests và đối chiếu artifact; số liệu/đếm/runtime thật trong `PHASE9_REPORT.md`. Yêu cầu triển khai UI hoặc phân quyền không thuộc lần này. Không chạy lại Official Test để chọn mô hình. Mọi phát triển tiếp theo phải giữ provenance và không gọi replay đã xem là test độc lập.
