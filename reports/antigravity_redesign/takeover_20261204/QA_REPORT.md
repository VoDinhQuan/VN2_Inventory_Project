# QA tiếp quản VN2 Intelligence — 04/12/2026

Đạt nghiệm thu chức năng sáu trang trong môi trường được kiểm. Profile full-suite V1 trong snapshot độc lập đạt; **full suite trực tiếp ở root vẫn bị frozen reference guard từ chối** do hai UI design assets, được giữ nguyên và công khai. Không dùng QA giao diện để tuyên bố nghiên cứu V2/19 findings đã hoàn tất hoặc đồ án đủ bằng chứng bảo vệ vô điều kiện.

## Kết quả thực thi

| Nhóm | Kết quả | Bằng chứng |
|---|---|---|
| Baseline UI trước sửa | 39 pass, 39,62 s | `before_ui_tests.xml` / log |
| Live UI sau sửa date/reset | 44 pass, 72,24 s | `live_ui_final.xml` |
| Full root (giữ kết quả thật) | 333 pass, 2 fail, 1 error, 3 warnings, 276,86 s; ba outcomes do reference20-vs18 | `full_tests.xml`, `.log`, `test_execution.json` |
| Full snapshot V1 cuối | 336 pass, 0 fail/error/skip, 3 warnings, 387,65 s; subprocess398,16 s; exit0 và source change list rỗng | `frozen_reference_final/{tests.xml,tests.log,execution.json}` |
| Playwright desktop | 18 lượt sáu trang ×1280/1440/1920; header60px, không clipped KPI/overflow hoặc JS error | `browser_acceptance/checks.json`, ảnh top/mid |
| Biểu đồ | 45 plot instances có traces, legend cost ẩn/hiện thật | `browser_acceptance/checks.json:graph_checks/actions` |
| Native interactions | 45 thao tác; chọn dòng thật → sản phẩm182 | `browser_acceptance/actions.json`, `order_selected.png` |
| EDA nâng cao | Phân bố, segmentation và nút checksum tạo bảng thật; không JS error | `advanced_eda/checks.json`, ảnh |
| HTTP/Agent API | 21 thao tác, CSV HTTP200 | `http_final/summary.json`, snapshots/server.log |
| Downloads | 12 CSV không rỗng; đơn, history, forecast, comparison và inventory đối chiếu SQL | `csv_verification.json`, `verify_exports.py`, `browser_acceptance/downloads/` |
| Numerical reconciliation | 16 configs, MAE/RMSE/WAPE/cost/fill và full-template CSV599 | `data_acceptance/verification.json` |
| Preservation | 2.437 files giữ SHA; legacy baselines2.113/186 đúng; DB quick_check ok | `protected_before.json`, `historical_baselines.json`, `data_acceptance/verification.json` |
| Types/dependencies | Mypy5 file đạt; pip check0; Playwright1.65.3, Streamlit1.67.0, Python3.11.9 | `mypy_final.log`, execution/environment checks/pip freeze |

## Phạm vi browser và export

Khởi chạy server Streamlit thật tại port local riêng, Chrome/profile riêng; không kết nối vào hoặc đóng server/trình duyệt của người dùng. Playwright mở URL gốc rồi click sidebar. Chờ đúng trang/ready/stale states, Plotly và filter hiển thị; không dùng ảnh tĩnh làm chức năng. Đã mở ảnh thật cả sáu trang sau cùng và so với HTML reference.

Kiểm dropdown store/product đúng cặp thật, giữ filter khi chuyển trang, reset, date segments/blur và historical empty state, H1/H2/H3, cả năm forecast models, pair/origin/lookback, bốn sort options, tab16, runtime/SHAP selector, model/snapshot tồn kho, search rỗng, tuần đặt, positive checkbox, CSV khi bảng rỗng, click grid bằng mouse, policy phụ, What-if form và help. Test AppTest còn chạy What-if thật trong session/sandbox như trước; browser chỉ xác minh form này sẵn có, không tối ưu policy hoặc ghi Official mới.

Native download được lưu bằng `page.expect_download()` và đối chiếu độc lập: ba submission files đúng số lượng SQL; history đúng Store0/Product182 và đơn vị bán từng tuần; forecast H1–H3 đúng predictions SQLite; hai bảng comparison đủ16 configs và costs; tồn kho/chi phí join đúng InventoryStates với SimulationResults. CSV orders luôn599 cặp/thứ tự template dù bảng lọc rỗng. Các primitive ví dụ trong tests không thay thế dataset hoặc KPI ứng dụng.

Nguồn phương pháp QA: [Playwright downloads](https://playwright.dev/python/docs/downloads), [Playwright Python](https://playwright.dev/python/docs/intro); API Streamlit được đối chiếu docs/source của bản cài đặt. Các native React Aria controls cần thao tác đúng loại: combobox input.value, checkbox label, date spinbuttons rồi blur; Glide scroller nhận mouse trên canvas. Các probes chưa dùng đúng DOM giữ nguyên dưới interactions_01..11, không tính là pass. Interactions12/13 là các lượt hoàn chỉnh; bản nghiệm thu đủ ma trận là browser_acceptance.

## Tách profile frozen reference

Hai thiết kế Antigravity được thêm ở reference/ui, còn `reference_hashes()` V1 cố ý inventory toàn cây. `verify_frozen()` từ chối inventory20 thay vì18. Giữ source/hash manifest và legacy tests; không tăng số18 thành20 để ép pass hoặc bỏ kiểm tra. `run_ui_acceptance.py` xác minh mọi hash original, từ chối additions ngoài đúng hai design paths, copy current files byte-exact sang workspace độc lập và chạy toàn bộ tests gốc/mới với đúng research inventory.

Lượt snapshot đầu có336 tests đạt nhưng runner exit1 do harness browser đang thay đổi; giữ execution.json và certificate lịch sử, không gọi đó là gate pass. Sau khi chốt date-state và harness, lượt frozen_reference_final chạy lại toàn bộ, không có file nào thay đổi trong lúc test và exit0. Collection336 được đối chiếu XML/ID duy nhất; không hardcode số test làm điều kiện chất lượng.

Snapshot workspace/DB/models là bản sao, không hardlink, không monkeypatch checksum/guard. Môi trường Python/venv dùng chung, vì vậy đây không phải chứng nhận cài sạch. Root full-suite failure vẫn tái hiện nếu chạy profile khác; manual đưa lệnh đúng cho legacy reproducibility. Ứng dụng chính chạy trực tiếp trên database live đã giữ hash.

## Lượt trung gian và giới hạn

Giữ alt warnings và ảnh Antigravity cũ, before audit mới, mọi probe thất bại. HTTP01 thiếu status, probe phiên mới ready và HTTP02/final đạt21; không dùng HTTP01 làm nghiệm thu. Probe SQL đầu nhầm nơi lưu end_inventory, được sửa join theo physical schema; `csv_probe_01.json` ghi lỗi, không chỉnh DB. Cảnh báo bare-mode cache khi harness import services xuất ở tiến trình QA, không phải lỗi server app. Server logs nghiệm thu không có lỗi/warning runtime mới được phát hiện.

Ba warnings unit suite là Pandas categorical và hai LightGBM eval_set deprecation V1. Không đổi source nghiên cứu để xóa warnings. Thời gian browser223,92 s gồm captures/actions và có tải QA đồng thời, không phải benchmark latency hoặc bằng chứng tăng tốc.

CSS Antigravity còn selector phụ thuộc DOM Streamlit; đã kiểm bản1.67, cần rerun browser khi nâng version. Không chứng nhận mobile/tablet, accessibility đầy đủ, security public, cài sạch hay cold deep link. Dùng URL gốc → sidebar trong demo. Raw trace ZIP và workspace QA giữ local/ignored; muốn chuyển máy cần bundle hoặc chạy lại. Không push/merge, không thay phương pháp ML, không chọn/tune lại bằng Official Test và không đóng các findings nghiên cứu cũ.
