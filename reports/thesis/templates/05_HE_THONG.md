# Chương 5. Phân tích, thiết kế và xây dựng hệ thống

## 5.1. Bài toán hệ thống và yêu cầu

Retail Inventory Intelligence – VN2 Decision Support System là hệ thống hỗ trợ quyết định (DSS) nghiên cứu local. Hệ thống giúp người dùng xem dữ liệu đã kiểm định, đối chiếu forecast/actual, giải thích đề xuất đặt, so policy và chạy What-if trên lịch sử. Nguồn yêu cầu là rule VN2 và các chức năng đã triển khai; không tuyên bố đã khảo sát doanh nghiệp hoặc nhận nghiệm thu người dùng thật.

Stakeholders gồm người lập kế hoạch, người vận hành pipeline và người phản biện kết quả. Các actor này mô tả vai trò sử dụng, **không là phân quyền tài khoản đã triển khai**. Dashboard không có đăng nhập/RBAC, ERP, thanh toán hoặc gửi đơn tới nhà cung cấp. PurchaseOrders là dòng quyết định mô phỏng.

**Bảng 5.1. Yêu cầu nghiệp vụ và hiện thực**

| Nhu cầu | Chức năng hiện có | Bằng chứng |
|---|---|---|
| Hiểu nguồn và chất lượng | Audit/load, quality views, checksum | Data Audit; data_loader; trang quality |
| Ra quyết định có xét độ trễ | H1–H3, pipeline, projection, target/order trace | inventory_engine, policies, orders page |
| So sánh công bằng | Common scopes, official score window, model/policy IDs | experiment_tracking, DB, compare page |
| Truy vết và báo cáo | Manifest/model/source context, CSV và report export | repositories, export, submission tests |
| Đánh giá giả định | Historical MA26 What-if với controls thật | scenario service, whatif page, smoke |

Nguồn: `docs/SRS.md`, `docs/USE_CASE_SPECIFICATION.md`, source Phase 9–11. SRS Phase 9 ghi scope thời điểm CLI; chương này bổ sung lớp UI đã hoàn thành Phase 10, không chép các mục “chưa có dashboard” thành trạng thái hiện tại.

Các yêu cầu phi chức năng được kiểm tra trong phạm vi local: dữ liệu bất biến, reproducibility, read-only query, error/empty states, ràng buộc khóa, config/path portable và phản hồi có cache. Chưa có bằng chứng SLA, high availability, tải nhiều người dùng hoặc pentest. Không dùng cụm “production-quality” như chứng nhận đã vượt qua các kiểm tra chưa chạy.

## 5.2. Kiến trúc và module

{{diagram.current}}

Sơ đồ5.1 mô tả hệ thống hiện tại: UI truy cập SQLite/repositories và model/result artifacts qua `dashboard/services/`, rồi trình bày bằng components/pages. App không huấn luyện lại khi thay filter. Cache data có revision/TTL, mỗi query mở connection read-only, inference resource có lock. Pipeline train vẫn đọc files, SQLite là projection hậu nghiệm chứ không âm thầm thay nguồn train.

{{diagram.architecture}}

Sơ đồ5.2 lưu chi tiết backend ở Phase9 để truy vết quá trình hiện thực; các đường UI hiện tại được mô tả ở Hình5.1.

**Bảng 5.2. Phân công module thực tế**

| Module | Trách nhiệm |
|---|---|
| config, data_loader, data_audit | Paths/schema/keys/split và audit |
| preprocessing, stockout_handler, features, targets | Raw/effective/weights, as-of feature và nhãn |
| baselines, forecasting, model_training, models | Fit/inference/schema và multi-horizon estimators |
| inventory_state, inventory_engine, policies, optimization | Tồn/pipeline/timing/decision/grid |
| official_adapter, submission | So nguồn chính thức và đúng template order |
| experiment_tracking, metrics | Freeze/replay/manifest và metric |
| database, repositories | Schema/import/query/reconciliation |
| qa, validated_import, feature_panel_v2 | Boundary kiểm chứng và bản sửa không thay frozen research |
| dashboard/services, components, pages | Data/inference/scenario services và trình bày |

Nguồn: inventory source ở `source_read_inventory.json`. Coupling service tới FrozenForecaster trong script runner vẫn là nợ kỹ thuật; chưa refactor source frozen chỉ để sơ đồ đẹp hơn.

## 5.3. Use cases và các luồng xử lý

{{diagram.use_cases}}

Các use case lõi được truy cập qua CLI/Python và các màn hình tương ứng. Người vận hành audit/import; analyst tra cứu/dự báo/mô phỏng; reviewer so sánh và truy nguồn. UI không cung cấp mọi thao tác train hay import như một nút nghiệp vụ. Chi tiết precondition/postcondition/exception ở `docs/USE_CASE_SPECIFICATION.md`.

**Bảng 5.3. Đặc tả rút gọn use case đề xuất đặt hàng**

| Thành phần | Nội dung đã triển khai |
|---|---|
| Tiền điều kiện | Có run/artifact đúng checksum, origin và cặp hợp lệ, state/pipeline sẵn |
| Luồng chính | Chọn run/cặp/origin → tải inputs as-of → forecast/trace → so target−base → hiển thị/explain → export |
| Hậu điều kiện | Xem được receipts/target/orders; CSV đầy đủ template, không gửi đơn thật |
| Luồng lỗi | Thiếu model/DB/results hoặc scope rỗng: thông báo có hướng xử lý, không fake fallback |

Nguồn: `dashboard/services/decisions.py`, `src/order_explanation.py`, tests dashboard/submission. Export toàn bộ template không bị cắt theo SKU đang xem, tránh submission thiếu cặp.

{{diagram.activity_import}}

Nhận xét: dữ liệu chỉ được commit sau validation và reconciliation; lỗi giữa transaction phải rollback, không để batch nửa chừng.

{{diagram.activity_decision}}

Nhận xét: lựa chọn policy không nhận realized demand tương lai. Simulator mới đọc demand sau khi quyết định được ghi ở runner chính thức.

{{diagram.sequence_import}}

Nhận xét: boundary Phase 11 bổ sung `validated_import` trước legacy importer trong sequence này; v1 giữ nguyên bytes để bảo toàn provenance. Reuse DB cần so values, không chỉ row counts.

{{diagram.sequence_decision}}

Nhận xét: forecast là đầu vào quyết định; actual dùng hậu kiểm/mô phỏng, không đi ngược vào feature của quyết định đã ghi.

## 5.4. Data flow và cơ sở dữ liệu

{{diagram.dfd_context}}

{{diagram.dfd_level1}}

Nhận xét cho hai DFD: nguồn raw, artifacts generated và reports là các kho dữ liệu khác vai trò. DB không biến simulated inventory thành quan sát tồn kho doanh nghiệp.

{{diagram.erd}}

SQLite được chọn vì quy mô local và khả năng kiểm constraint/truy vấn bằng file. Schema vật lý ở `database/schema.sql`, thiết kế logical/physical chi tiết tại `docs/DATABASE_DESIGN.md`. Các bảng STRICT có PK/FK/UNIQUE/CHECK và index phục vụ lọc run/cặp/time. WeeklySales và StockAvailability tách riêng; NULL giữ missing/unknown, không default0.

**Bảng 5.4. Grain và khóa chính của nhóm dữ liệu**

| Nhóm | Bảng và khóa tiêu biểu | Provenance |
|---|---|---|
| Thực thể/quan sát | Stores, Products, StoreProducts(SP), WeeklySales/StockAvailability(SP, date), RawInitialStates(SP, as_of) | Source artifact, split và calendar |
| Registry | Models, ModelArtifacts, InventoryPolicies, Artifacts, ImportBatches | Config/hash/cutoff/imported_at |
| Run context | SimulationRuns, RunModels, RunArtifacts | run_id/model_id/policy_id, flags scope, seed/commit |
| Forecasts | Run/model/policy+SP+origin+horizon+quantile | target/fit/flags cutoff, artifact; generation time nếu thật có |
| Inventory | InventoryStates(run, SP, as_of), InventoryPipeline(+arrival) | Generated/simulated, context qua FK |
| Orders/results/metrics | PurchaseOrders, SimulationResults, ExperimentMetrics | Decision/arrival/scoring period và source |

Nguồn: SQL schema/physical schema QA. Surrogate hay sentinel kỹ thuật không được nhầm là business keys: quantile−1 biểu diễn point forecast, horizon0 của metric là tổng hợp. Hierarchy snapshot có phụ thuộc bắc cầu nên không tuyên bố toàn schema đạt3NF/BCNF; đây là denormalization có chủ đích đã ghi lại.

DB hiện có {{db.SimulationRuns}} runs, {{db.Forecasts}} forecast rows và {{db.ExperimentMetrics}} metrics. Cùng số hàng chưa chứng minh đúng; QA so raw keys/values, official outputs, OOF và metric provenance. Không dùng import timestamp giả làm thời điểm forecast của OOF vốn không ghi timestamp đó.

## 5.5. UI/UX và hướng dẫn sử dụng

Giao diện tiếng Việt dùng navy/trắng/xám, xanh lá cho trạng thái tích cực và Plotly tương tác. Sidebar đồng bộ run/cửa hàng/sản phẩm/khoảng ngày; product phụ thuộc store để không chọn cặp không có thật. Filter theo tuần nghiệp vụ, không theo ngày máy chạy2026. Có loading, empty state và error state.

Các trang hiện có: Tổng quan; Khám phá; Chất lượng; Phân tích nhu cầu; Dự báo; Quản lý tồn kho; Đề xuất đặt hàng; Mô phỏng chính sách; So mô hình; What-if; Giải thích; Xuất báo cáo/giới thiệu. Tổng quan tính cost theo giao của bộ lọc với score window; không cộng setup vào primary score. Dự báo cho chọn origin và hiển thị actual sau origin như hậu kiểm, không như thông tin có trước khi đặt.

Trang orders thể hiện on-hand, transit, forecast H1–H3, projected stock, target, quantity và lý do. What-if cho đổi cost/L/safety/coverage/q/policy nhưng dùng historical MA26 và warm-up riêng; sidebar model không biến nó thành backtest final ML. Importance/SHAP hiện từ rolling OOF H1 với cutoff/sample ghi rõ; không phải local SHAP mọi SKU hoặc final weights.

Để chạy: `.venv/Scripts/python.exe -m streamlit run dashboard/app.py --server.address=127.0.0.1`. Chuẩn bị assets theo README; mở localhost, chọn scope, xem KPI trước khi thu hẹp cặp, rồi thử What-if và export. [Hướng dẫn chi tiết](../../docs/USER_MANUAL.md) và [kịch bản demo](../../docs/DEMO_SCRIPT.md) là phụ lục vận hành. Khi thiếu artifacts, app báo lỗi thay vì tạo random data. Các kiểm tra chức năng và giới hạn được lượng hóa ở Chương 6.
