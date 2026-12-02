# Professional Graduation — Báo cáo kiểm thử

Ngày 03/12/2026. **PASS trong phạm vi chức năng và UI đã kiểm chứng.** Kết luận này không chứng nhận toàn bộ nghiên cứu, bảo mật hoặc vận hành production.

## Test và smoke test

- Full suite cuối: **307 passed, 0 failure/error/skip**, 3 cảnh báo V1. Pytest mất 338,61 giây; subprocess mất 341,42 giây. Bằng chứng: `pytest_final.log`, `full_tests_final.xml`, `test_execution_final.json`. Bao gồm tests cũ của Enterprise/Graduation, 59 test audit và 6 test Professional mới. Không xóa hoặc sửa assertions cũ để che lỗi.
- HTTP trên server thật: **16 kiểm tra đạt**, CSV trả HTTP 200. Đã thao tác bộ lọc cửa hàng, reset, lookback, tab 16 cấu hình và tìm kiếm không có kết quả. Lần đầu Agent API từ chối chọn dataframe với `action_unsupported`; giữ nguyên `smoke/request_error.json`. Thao tác đó được thay bằng click Chrome thật, không giả lập thành công của API.
- Chrome cuối: **30 tổ hợp trang/kích thước**, không runtime JavaScript exception và không tràn ngang toàn trang tại 1920 × 1080, 1440 × 900, 1366 × 768, 768 × 1024, 390 × 844. Click dòng thứ hai trên canvas thực hiển thị đúng giải thích cửa hàng 0 / sản phẩm 182. Có 30 ảnh trước, 30 ảnh sau lượt đầu, 30 ảnh sau lượt kiểm soát và ảnh dòng được chọn.
- Đã mở xem ảnh overview desktop, forecast 1440, compare 1440, inventory 1366 và ảnh chọn dòng. Tablet/mobile có kiểm DOM và lưu ảnh; không tuyên bố đã xem từng pixel của mọi ảnh. Kiểm tra DOM riêng sau khi trang Compare ổn định xác nhận ba bộ lọc còn đủ, container cao 85,5 px (`filter_inspection/state.json`). Ảnh chụp sớm trong chuyển trang có thể chứa layout đang thay đổi; không tái hiện được lỗi source làm mất bộ lọc.

## Đối chiếu dữ liệu

- **538 file đã khóa**, không thay đổi checksum trước/sau. Database SHA-256: `3d2c374a32bc3bdbdc9f774a4e68f63b20607a8f97d0356e8f8a60d3c3e5d4c7`. Không đổi `src`, configs nghiên cứu, reference, dữ liệu, models, results hoặc database.
- CSV đủ **599 cặp**, không sai khác số lượng, đúng thứ tự template, khớp `PurchaseOrders` đã lưu. Bộ lọc bảng không làm mất dòng khỏi submission.
- Đối soát **16 cấu hình** bằng SQL/NumPy: sai khác lớn nhất MAE/RMSE/WAPE là `8,88e-16`; sai khác chi phí và fill rate đều bằng 0. Không sửa artifacts để ép kết quả khớp. Chi tiết trong `integrity_and_numerical.json`.

## Thời gian trước và sau

Hai lượt dùng cùng máy, entry, thứ tự trang và viewport; mỗi lượt mở server và Chrome profile mới. Lượt sau có kiểm soát chạy sau khi full tests/smoke kết thúc. Lượt sau đầu tiên chịu tải đồng thời được giữ riêng và không dùng trong bảng này. Số đo là thời gian chờ UI/biểu đồ trong harness, không phải benchmark throughput server.

| Độ rộng viewport | Tổng chờ 6 trang trước (giây) | Sau, lượt kiểm soát (giây) |
|---:|---:|---:|
| 1920 | 55,51 | 29,20 |
| 1440 | 32,49 | 19,40 |
| 1366 | 25,75 | 19,76 |
| 768 | 26,32 | 20,38 |
| 390 | 27,53 | 20,23 |

Tổng 30 lần chuyển trang: **167,60 giây trước**, **108,98 giây sau**. Mỗi phiên bản chỉ đo một lượt; cache hệ điều hành, nhiệt độ và tác vụ ngoài phiên kiểm thử chưa được kiểm soát. Không quy toàn bộ chênh lệch cho code hoặc khẳng định mức tăng tốc tổng quát/có ý nghĩa thống kê. Lượt sau có 14 biểu đồ mỗi vòng sáu trang, so với 7 của baseline. Caching SQL hiện có được tái sử dụng; thay bộ lọc không huấn luyện lại.

## Lệnh kiểm tra

```powershell
.venv/Scripts/python.exe -X utf8 scripts/check_professional_graduation.py --phase before --output reports/graduation_ui/screenshots/before
.venv/Scripts/python.exe -X utf8 -m pytest -q tests audit_tools/phase13_1/tests --junitxml=reports/graduation_ui/full_tests_final.xml
.venv/Scripts/python.exe -X utf8 scripts/smoke_professional_graduation.py --output reports/graduation_ui/smoke_final
.venv/Scripts/python.exe -X utf8 scripts/check_professional_graduation.py --phase after --output reports/graduation_ui/screenshots/after/controlled
```

Khi chạy lại, dùng output/run mới, không ghi đè các thư mục bằng chứng đã có. Các lượt full suite và 15 test Graduation trung gian được giữ riêng; kết luận cuối sử dụng đúng lượt 307 test cuối. Server/Chrome do công cụ mở đã được dừng. Launcher được kiểm tra entry và lệnh CLI tương đương; chưa double-click launcher trong desktop của người dùng.

## Giới hạn còn lại

Chưa kiểm tra cài sạch, huấn luyện lại, triển khai công khai, audit bảo mật hoặc diễn tập bảo vệ với sinh viên. Chưa duyệt mọi SKU, tổ hợp bộ lọc hoặc browser ngoài Chrome. Agent API không hỗ trợ chọn dataframe, nên kiểm tra này cần Chrome; hàm chọn dòng cũng có unit test. Bảng mobile cuộn nội bộ. Ba cảnh báo Pandas/LightGBM có sẵn được ghi nhận, không sửa nghiên cứu đã khóa để giấu cảnh báo. Chưa kiểm tra toàn diện screen reader/keyboard. Không tự chấm điểm hoặc khẳng định đã đủ điều kiện bảo vệ.
