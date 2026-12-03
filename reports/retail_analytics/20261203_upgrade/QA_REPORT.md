# Retail Analytics 1.1 — Báo cáo QA

Ngày 03/12/2026. **Đạt trong phạm vi sáu trang từ trang chủ, dữ liệu và thao tác đã kiểm chứng; còn giới hạn được liệt kê bên dưới.** Không dùng kết luận này để đóng findings nghiên cứu hoặc chứng nhận production.

## Kết quả thực thi

| Nhóm kiểm tra | Kết quả | Bằng chứng |
|---|---|---|
| Unit/integration/regression, kể cả audit tooling | 316 passed, 0 failure/error/skip; 3 cảnh báo cũ | `full_tests.xml`, `full_tests.log`, `test_execution.json` |
| Tests UI/nghiệp vụ trong phát triển | 30 passed, gồm 9 test mới và tests cũ | `development_tests.xml` và log |
| Type check các module UI đã sửa | 0 lỗi trong 5 file; exit 0 | `mypy_verified.log`, `mypy_execution.json` |
| HTTP trên source cuối | 21 thao tác đạt; CSV HTTP 200 | `http_final/summary.json`, từng response và `orders.csv` |
| Chrome năm viewport trên bố cục cuối | 30 tổ hợp trang/kích thước, 0 lỗi JS và 0 tràn ngang toàn trang | `screenshots/final/checks.json` |
| Chrome kiểm render/geometry kỹ hơn ở desktop | 12 tổ hợp 1280 × 800 / 1440 × 900; đủ bộ lọc, không dialog lỗi | `screenshots/verified_desktop/checks.json` |
| Điều hướng bằng link sidebar thực | 12 tổ hợp desktop đạt; chọn dòng vẫn đúng | `screenshots/sidebar_acceptance/checks.json` |
| Chọn dòng đặt hàng | Click canvas dòng thứ hai thật, giải thích đúng cửa hàng 0 / sản phẩm 182 | `order_selected.png`, trường `row_selection` trong browser JSON |
| SQL/NumPy và CSV | 16 cấu hình, 599 cặp, 0 sai khác lượng đặt/thứ tự | `data_verification_final.json`, log và execution metadata |
| Tài sản bất biến | 683 file giữ nguyên danh sách và SHA-256 | `frozen_before.json`, kết quả verification |

Pytest chạy 237,20 giây; subprocess 239,97 giây. Đây là thời gian bộ kiểm thử, không phải latency mô hình hoặc thời gian mở trang. Full suite cuối bao gồm kiểm tra forecast cutoff/leakage, lead time, simulator, submission, database, Enterprise và Graduation hiện có. Các test mô hình dùng fixture nhỏ theo bộ test cũ; không huấn luyện lại thực nghiệm nghiên cứu hoặc tạo Official decisions mới.

Ba cảnh báo: một Pandas categorical tương thích phiên bản tương lai và hai LightGBM `eval_set` deprecated trong tests mô hình V1. Không sửa source nghiên cứu để giấu cảnh báo. Bare-Python gọi cache helper có thể ghi “No runtime found”; kiểm chứng dữ liệu cuối lưu stdout/stderr và exit code thực bằng subprocess.

## Kiểm tra số liệu độc lập

Các metric MAE/RMSE/WAPE được tính lại từ từng prediction và actual bằng NumPy; chi phí và fill rate tính trực tiếp SQL trên cùng SKU/tuần chấm điểm. Sai khác lớn nhất: forecast metric `8,88e-16`, cost `9,09e-13` EUR, fill rate `0`; đều dưới tolerance tuyệt đối `1e-9`. Không chỉnh artifacts để khớp.

CSV so toàn bộ `PurchaseOrders` của tuần quyết định đã lưu, không chỉ kiểm schema hoặc tổng. Đủ 599 cặp, lượng nguyên không âm và đúng thứ tự template. HTTP xác nhận CSV không đổi khi bật chỉ cặp cần đặt và tìm kiếm không ra kết quả.

683 file gồm 538 tài sản nghiên cứu và 145 file bằng chứng UI trước. Không thay `src`, configs nghiên cứu, reference, dữ liệu, models, results, database hoặc báo cáo Professional cũ. Database SHA-256: `3d2c374a32bc3bdbdc9f774a4e68f63b20607a8f97d0356e8f8a60d3c3e5d4c7`.

## Rà soát trực quan và thiết bị

Đã mở xem sáu trang ở 1280 và 1440, cả ảnh gốc và crop vùng nội dung để đọc bảng/KPI. Ảnh gốc giữ nguyên; crop trong `visual_review/` và `filter_crop_diagnostic.png` chỉ phục vụ rà soát, không thay screenshot gốc. Kiểm tra DOM xác nhận bộ lọc có tọa độ/kích thước đúng, đủ ba widget, app ở trạng thái `notRunning`, biểu đồ đã mount, không exception và không tràn ngang toàn trang.

Đã giảm chiều cao bộ chọn Dự báo/Tồn kho và chuyển nhận xét So sánh xuống dưới kết quả sau khi xem ảnh. Bảng trạng thái chỉ tô màu ô; không tự gán tồn cao. Hình chụp dòng chọn xác nhận giải thích thay đổi theo đúng SKU. Bảng rộng cần cuộn ngang nội bộ; không ép các cột chi tiết lên một màn hình mobile.

1920 × 1080, 768 × 1024 và 390 × 844 có screenshot/DOM/runtime check. Không tuyên bố đã kiểm từng pixel của tất cả ảnh hoặc toàn diện screen reader/keyboard. Điều hướng, widget native hỗ trợ bàn phím; chưa diễn tập một quy trình hoàn toàn bằng bàn phím.

## Các probe trung gian và giới hạn chưa xử lý

- `http_01` gọi nhầm route `overview` thay vì route mặc định rỗng; `http_02` truyền run ID thay vì nhãn option theo Agent API. Giữ response lỗi, sửa harness đọc đúng protocol/options; không tính hai lượt này là HTTP nghiệm thu. `http_final` chạy lại đạt 21 thao tác trên source cuối.
- Mypy ban đầu phát hiện ba lỗi annotation của định dạng số và tuple arguments. Đã dùng `str.maketrans` hai chuỗi và truyền Store/Product tường minh; kết quả số giữ nguyên và bộ test cuối đạt.
- Các lượt chụp trung gian chỉ chờ marker/biểu đồ chưa đủ để kết luận mọi vùng đã sẵn sàng. Harness được bổ sung kiểm app state, geometry, frame và dialog thực. Một thử nghiệm `fromSurface=False` tạo ảnh đen trong `screenshots/acceptance/`; **không dùng thư mục này để nghiệm thu trực quan**. Bằng chứng trung gian vẫn giữ, không che hoặc thay ảnh.
- Probe mở thẳng `/compare` trên server/profile mới xuất hiện dialog native “Page not found” dù phía sau có nội dung trang (`filter_diagnostic/compare_1280.png`). Không tái hiện trong luồng mở trang chủ trước rồi chuyển trang. **Giới hạn còn mở:** dùng URL gốc/launcher và sidebar cho demo; chưa chứng nhận deep link lạnh. Không nâng dependency hoặc sửa routing framework ngoài phạm vi giao diện để che dialog.
- Chưa kiểm cài sạch trên máy khác, mọi SKU/tổ hợp bộ lọc, browser ngoài Chrome, multi-user, bảo mật triển khai công khai hoặc diễn tập bảo vệ. Ưu tiên font có fallback, không bảo đảm Inter đã cài trên mọi máy. Sidebar native khoảng 256 px thay vì ép 220–240 px bằng CSS nội bộ.
- Không công bố cải thiện tốc độ từ các lượt chụp: điều kiện chờ đã thay đổi, có lượt chạy cùng full tests và chỉ một số lượt mỗi cấu hình. Runtime replay hiển thị có nguồn nhưng chịu cache dùng chung, không chứng minh latency độc lập.

## Chạy lại không ghi đè bằng chứng

Chọn thư mục output mới cho mỗi lượt:

```powershell
.venv/Scripts/python.exe -X utf8 -m pytest -q tests audit_tools/phase13_1/tests --junitxml=DUONG_DAN_MOI/tests.xml
.venv/Scripts/python.exe -X utf8 scripts/smoke_retail_analytics.py --output DUONG_DAN_MOI/http
.venv/Scripts/python.exe -X utf8 scripts/check_retail_analytics.py --phase after --output DUONG_DAN_MOI/browser --widths 1280 1440 --sidebar
.venv/Scripts/python.exe -X utf8 scripts/verify_retail_analytics_data.py --baseline reports/retail_analytics/20261203_upgrade/frozen_before.json --csv DUONG_DAN_MOI/http/orders.csv --output DUONG_DAN_MOI/data_verification.json
```

Browser/HTTP scripts chỉ mở localhost bằng venv, dùng Chrome profile tạm và dừng các process do chúng tạo. Không dừng ứng dụng hoặc Chrome của người dùng. Không bật Agent API trong cấu hình triển khai. Báo cáo cuối chỉ áp dụng cho phạm vi bằng chứng nêu trên, không tự chấm đồ án hoặc xác nhận sẵn sàng bảo vệ.
