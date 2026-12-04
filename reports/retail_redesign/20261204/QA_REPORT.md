# QA Retail Analytics Redesign — 04/12/2026

Đã kiểm bản sáu trang sau đối chiếu HTML preview. Phạm vi là chức năng giao diện và bảo toàn nghiên cứu, không phải chứng nhận production, nghiên cứu V2 hoặc đóng findings V1. Source base `c443cbba`; mỗi lượt kết quả có tên riêng, không ghi đè evidence cũ.

| Kiểm tra | Kết quả thật | Bằng chứng |
|---|---|---|
| Full pytest cuối sau preview | 331 pass, 0 fail/error/skip, 3 warnings V1; pytest 230,02 s, subprocess 233,04 s | `preview_acceptance_tests.xml`, `preview_acceptance_tests.log`, `preview_acceptance_execution.json` |
| Mã trong lúc test | Không thay đổi; lưu hash mã thực thi | `preview_acceptance_execution.json: source_hashes / changed_during_execution` |
| UI riêng | 39 pass, 35,52 s; gồm 9 regression mới | `preview_ui_tests.xml`, `tests/test_retail_redesign.py` |
| Collection | 331 IDs, 331 duy nhất; đối chiếu classname/name XML | `collection.json`, `collection.log`, `final_verification.json` |
| Type check | Mypy 7 file thay đổi/chính, exit 0 | `preview_mypy.log`, `preview_mypy_execution.json` |
| Dependencies | pip check: No broken requirements found | `pip_check.log` |
| HTTP app thật | 21 thao tác đạt, download CSV HTTP200 | `preview_http/summary.json`, snapshots, `orders.csv`, `server.log` |
| Chrome thật | 6 trang × 3 viewport =18 lượt; 0 JS exception, không overflow toàn trang/dialog lỗi; filter hiện đủ | `preview_visual/checks.json`, `*.png`, `server.log` |
| Chọn dòng | Click canvas dòng thứ hai → giải thích sản phẩm 182 | `preview_visual/order_selected.png`, `checks.json:row_selection` |
| SQL và export | 16 cấu hình khớp metric/cost/fill; CSV đủ 599 cặp, thứ tự template/số lượng DB chính xác | `preview_data/verification.json`, `demand_h1.csv`..`demand_h3.csv` |
| Bảo toàn | 2.113 protected files không đổi SHA; SQLite quick_check ok | `protected_before.json`, `preview_data/verification.json` |

## Phương pháp kiểm tra

Full command: `.venv/Scripts/python.exe -X utf8 -m pytest tests audit_tools/phase13_1/tests --junitxml=DUONG_DAN_RUN_MOI/tests.xml -q`. Không dùng số test cố định như tiêu chí chất lượng: count lấy từ collection/XML, kiểm ID duy nhất và outcome từng case. Các regression mới so sánh trực tiếp SQL/NumPy cho H1/H2/H3, cả toàn danh mục lẫn SKU cụ thể; kiểm clipping historical/score, tuần cuối không có H1, actual thiếu khác 0, duplicate forecast bị từ chối, đổi cửa hàng bỏ sản phẩm không hợp lệ và empty state thật qua AppTest.

Mypy sử dụng `--explicit-package-bases --ignore-missing-imports --follow-imports=silent`; bảy file được ghi rõ trong execution JSON, không khẳng định đã type-check toàn bộ dependencies. Ba warnings là Pandas categorical ở forecasting V1 và hai deprecation eval_set LightGBM trong test; không sửa mã nghiên cứu để xóa cảnh báo. Bare-mode cache warnings ở verifier chỉ đọc xuất ra stderr được giữ log; server Streamlit thực trong HTTP/Chrome không có Traceback/ERROR/deprecation mới được phát hiện.

HTTP dùng Agent API của Streamlit đang cài, mở sáu trang, tải submission, bật positive, tìm kiếm không khớp vẫn xuất đủ CSV, đổi model, store, reset, lookback, tab16 và historical empty state. Agent API không hỗ trợ thao tác chọn dataframe nên kiểm riêng bằng click Chrome thực. Không dùng assertion trên một hàm giả thay cho toàn ứng dụng.

Chrome dùng server mới/profile tạm riêng, mở URL gốc rồi click sidebar, chờ đúng H1/ready/completion marker, Plotly và bộ lọc có hình học hiển thị. Đã mở ảnh thật của cả sáu trang, gồm 1280/1440/1920 và ảnh chọn dòng. Lưu 18 ảnh đầu trang, 18 ảnh sau cuộn và 1 ảnh selection. DOM/ảnh không chứng nhận mọi thao tác trình duyệt hoặc accessibility. 84,46 giây của harness chỉ là thời gian một lượt chạy có tải QA khác; không dùng để tuyên bố cải thiện tốc độ.

Verifier query SQLite read-only, tính lại MAE/RMSE/WAPE và cost/fill trên cùng score window; so toàn bộ tập run_id với catalog. So bytes file CSV tải HTTP với template và quantities trong PurchaseOrders, không chỉ đếm dòng. H3 mặc định có đủ 599 cặp mỗi tuần và không lặp target; H1/H2 chỉ các tuần sẵn có. Database SHA giữ `3d2c374a32bc3bdbdc9f774a4e68f63b20607a8f97d0356e8f8a60d3c3e5d4c7`.

## Các lượt trung gian và giới hạn

`before/` lưu sáu ảnh hiện trạng và thao tác chọn dòng. `visual_01/` giữ bản đầu có lỗi cỡ chữ KPI; `visual_final/` và `visual_acceptance/` là các bản trước khi người dùng cung cấp HTML. `full_tests*` và `acceptance_tests*` là hai full suite trước bước đối chiếu preview, đều 331 pass; không dùng để thay evidence cuối `preview_*`. `data_acceptance.log` giữ lỗi PowerShell NativeCommandError khi redirect stderr WARNING; lần subprocess exit-code rõ ràng ở `data_verified`/`preview_data` mới được dùng nghiệm thu.

Probe chốt manifest lần đầu đọc nhầm log `pip_check.log` là UTF-8 trong khi PowerShell ghi UTF-16; `seal_probe_01.json` lưu lỗi. Đọc lại theo BOM và xác minh toàn bộ điều kiện trước khi tạo `final_verification.json`; không đổi log gốc hoặc bỏ qua điều kiện lỗi.

`git diff --cached --check` trên toàn evidence báo năm server logs có dòng trắng ở EOF do Streamlit sinh. Giữ nguyên log thô/checksum; kiểm whitespace riêng toàn bộ mã và Markdown thay đổi, không coi cảnh báo định dạng log là lỗi ứng dụng hoặc chỉnh evidence để làm sạch diff.

Không thay KPI/forecast nghiên cứu để khớp prototype. Không train/tune mô hình nghiên cứu, tạo Official decisions mới hoặc ghi đè canonical artifacts. Test fixtures có thể fit mô hình nhỏ/What-if trong sandbox/session để kiểm logic; SHA các tài sản bàn giao vẫn phải nguyên vẹn sau khi test.

Chưa chạy cài sạch, audit bảo mật public, kiểm accessibility toàn diện, test mobile/tablet trong lượt cuối hoặc xác nhận cold deep link đã được sửa. Các giới hạn khoa học/19 findings cũ giữ nguyên. Hệ thống dùng mô phỏng lịch sử, không đảm bảo mức phục vụ cho doanh nghiệp thực. Khởi động từ URL gốc rồi sidebar; kết luận QA chỉ áp dụng luồng và môi trường được ghi bằng chứng ở đây.
