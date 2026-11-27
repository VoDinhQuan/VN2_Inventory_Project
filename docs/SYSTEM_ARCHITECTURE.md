# Kiến trúc hệ thống

## 1. Kiểu kiến trúc và quyết định

Chọn modular monolith Python + SQLite local, xử lý batch. Dataset nhỏ về số chuỗi, nhưng OOF/results có nhiều dòng; relational projection/index phù hợp truy vấn theo run/date/SKU mà không cần server DB hoặc microservices. SQLite chuẩn thư viện Python, không thêm dependency runtime. Đánh đổi: một writer, không HA/RBAC/migration framework; không dùng cho ERP hoặc nhiều người ghi đồng thời.

Các entrypoint là CLI và API Python, chưa có HTTP service/dashboard. User yêu cầu Phase 9 thiết kế và triển khai database layer; sơ đồ không mô tả một UI hay auth chưa tồn tại.

## 2. Layers và module thực

| Layer | Module | Trách nhiệm / đầu ra |
|---|---|---|
| Observation/data audit | config/data_loader/data_audit/eda | Validate raw, historical/test gate, long Parquet và báo cáo |
| Transformation | preprocessing/stockout_handler/features/targets/feature_pipeline | Past-only train/inference features, raw giữ riêng |
| Forecast | baselines/models/forecasting/model_training/model_registry | Global direct H1–H3, quantiles, OOF và bundles |
| Decision | policies/optimization/order_explanation | Inventory position, projection, target/order, trace |
| Simulation | inventory_state/inventory_engine/official_adapter/submission | Pipeline/receipts/lost sales/cost và parity/export |
| Evaluation/tracking | backtesting/metrics/experiment_tracking/scripts | Frozen configuration, sequence/reveal, score, manifests/CSV |
| Persistence (Phase 9) | database/schema.sql, database.py, repositories/importer.py | Atomic projection từ verified artifacts, FK/version/provenance/reconciliation |
| Query (Phase 9) | repositories/observations.py, experiments.py | As-of history, scoped costs, forecast/order/position; parameterized SQL |
| Presentation hiện tại | docs/reports/CSV/CLI | Báo cáo tiếng Việt và đồ thị đã sinh; không có dashboard |

**Ranh giới quan trọng:** SQLite chưa thay thế file-based input của training/runner. Luồng thực là raw → pipelines → artifacts → importer → SQLite → repositories. Đây là một chiều ở Phase 9, không có DB event kích hoạt retrain/đặt hàng. `init_database.py`/`import_results.py` không chạy Official Test hoặc lựa chọn mô hình.

## 3. Provenance và contract

- Artifact identity=(relative_path,sha256), không dùng đường dẫn tuyệt đối trong DB. Input manifest/version và import options hình thành fingerprint/batch immutable.
- source_run_id là folder thực nghiệm Phase 8; run_id=source_run_id/EXPxx. Historical OOF có namespace phase5/phase6 riêng, policy forecast_only nghĩa không áp policy tồn kho, không là kết quả chính sách giả.
- Model identity gồm version_scope algorithm/final/rolling_oof. ModelArtifacts link file/horizon/fit cutoff; Forecasts lưu cutoff từng origin. Không dùng final weights làm provenance cho OOF.
- Một run có primary model và có thể có quantile auxiliary (EXP08). RunModels FK chặn model/policy không thuộc context; quantile auxiliary updated-flags không được gắn giả thành EXP08N chưa lưu q outputs riêng.
- Model bundles vẫn ở filesystem, chỉ local trusted pickle được đọc metadata. Database lưu path/hash/cutoff, không lưu model blob hoặc chạy pickle từ DB.
- Pipeline snapshot normalized theo arrival week; các tuần projection sau official horizon không có sales giả. Lost sales không carry; không có bảng backorder.

## 4. Deployment, vận hành và khôi phục

Một máy Windows + Python `.venv` 3.11.9; schema STRICT cần SQLite≥3.37, môi trường này 3.45.1. `VN2_DATA_DIR` theo loader; đường raw override cần vẫn nằm trong workspace để lưu relative provenance ở importer. `VN2_DB_PATH` hoặc CLI `--db`, đường tương đối tính từ ROOT. Không phụ thuộc cwd.

Writer dùng FK ON/WAL/busy_timeout 30s, BEGIN IMMEDIATE một import. Reader dùng URI mode=ro và query_only ON. Commit chỉ sau đối soát; lỗi rollback fact/batch, không sửa raw. Idempotence fingerprint giống trả kết quả đã import sau kiểm tra counts/integrity. Snapshot/options khác bị từ chối để tránh mix versions; muốn thay đổi phải chọn DB mới. Schema hash/version đổi cần migration rõ ràng hoặc DB mới; không tự nâng schema.

Sao lưu DB phải dùng SQLite backup API hoặc đóng writer/checkpoint trước copy; không copy riêng main file khi WAL còn hoạt động. Source artifacts và manifest vẫn là nguồn tái dựng; chỉ DB không đủ phục hồi các bundle/model/plots ngoài filesystem. Không có backup service tự động trong phase này.

## 5. Kiểm chứng và sơ đồ

`tests/test_database.py` kiểm tra constraints, temporal gate, missing, template ordering, rollback, readonly/version và import thật. Reconciliation kiểm tra raw từng khóa/giá trị, generated state/result/forecast và cost/metric. Báo cáo chạy thật ở `PHASE9_REPORT.md`/`reports/database/`. Không đánh giá lại chất lượng forecasting để thay tham số.

- [Architecture](diagrams/architecture.mmd)
- [Use cases](diagrams/use_cases.mmd)
- [Import activity](diagrams/activity_import.mmd)
- [Decision activity](diagrams/activity_decision.mmd)
- [Import sequence](diagrams/sequence_import.mmd)
- [Sequential decision sequence](diagrams/sequence_decision.mmd)
- [DFD context](diagrams/dfd_context.mmd) và [DFD level 1](diagrams/dfd_level1.mmd)
- [ERD](diagrams/erd.mmd)

DFD dùng nhãn E=external actor/source, P=process, D=data store. Entity/arrow trong DFD là luồng dữ liệu, không phải FK. ERD mới là quan hệ dữ liệu. Mermaid flowchart mô phỏng use-case boundary và ellipse vì Mermaid không có UML usecase grammar riêng; không tự gọi là UML parser-native.
