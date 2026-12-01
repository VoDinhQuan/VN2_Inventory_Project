# Kiểm chứng Phase 3

Ngày 27/11/2026, Asia/Saigon. Input duy nhất để EDA/segmentation là historical_long.parquet, SHA-256 khớp Data Audit trước đọc. Không nạp Sales Week 1–8, flags tương lai hoặc kết quả benchmark để tính EDA/phân nhóm. Kiểm tra bất biến reference chỉ hash byte các tệp, không phân tích nhu cầu test.

## Kết quả thực thi

- `scripts/run_eda.py`: 32 bảng CSV, 16 hình PNG và 16 SVG, figure_catalog.csv, summary.json và docs/EDA_REPORT.md. Tổng sản lượng276.648; nhóm/dimension sums đối chiếu nhất quán với tổng dataset.
- `tests/test_segmentation.py` và `tests/test_eda.py`: lần chạy nhóm Phase3 có22testpass; lần chạy toàn bộ cuối cùng **92pass,0fail,0skip**, không warning pytest. XML đầy đủ: pytest_results.xml. Các test Phase2 trong suite chỉ kiểm tra regression/parity đã cố định, không đưa kết quả test vào EDA.
- `notebooks/02_eda.ipynb`:10code cells chạy thành công; `03_stockout_analysis.ipynb`:5code cells chạy thành công; outputs được lưu thực tế, không có error output. Hai ví dụ cutoff2023-01-02/2023-07-03 chỉ minh họa API fit theo fold, chưa chọn lịch backtest hay mô hình.
- Đã xem trực tiếp PNG distribution, ADI/CV², top/bottom, zero–stockout, seasonality và missing để kiểm tra tiếng Việt, trục, đơn vị, chú thích và footer. Catalog có nhận xét định lượng cùng hàm ý dự báo/tồn kho cho đủ16hình.
- pip check: không phát hiện dependency hỏng. Không thêm dependency; raw/reference/processed đầu vào giữ nguyên checksum.

## Phạm vi kiểm thử

Expected độc lập: ADI=4/2=2 và CV²positive=2/9 cho [0,2,0,4]; all-sales CV=sqrt(11/3)/1,5. ACF [1,2,3,4] ở lag0/1/2 bằng [1,0,25,−0,3]. Có test bốn quadrant, equality thresholds, all-zero/constant/one-positive, missing/absent weeks, ABC crossing/ties, XYZ threshold cấu hình, cutoff bắt buộc, perturb sales tương lai không đổi nhãn fit, transform không refit, Unseen, từ chối official dates/split, duplicate và số âm.

Integration kiểm tra 599cặp/157tuần, checksum đầu vào, sums theo tất cả hierarchy, counts stockout/zero, scope descriptive, artifact PNG/SVG/catalog, cùng một guard cấm đọc file test/benchmark trong các hàm load/analysis. Pipeline không impute hoặc xóa outlier.

## Lỗi phát triển và giới hạn

Lần CLI đầu đã xuất artifacts nhưng dừng ở logging vì thiếu khai báo LOGGER trong run_eda.py; đã thêm logger và chạy lại thành công. Đã sửa khoảng trắng giữa các dòng bảng Markdown để bảng render đúng; bổ sung per-series trend table. Không sửa số liệu để test pass.

Matplotlib có thông báo INFO về mã số được vẽ như category (đúng mục đích). Kernel notebook có cảnh báo transport TCP từ thư viện; các cell chạy thành công, kernel dùng tạm và được đóng sau kiểm tra. Không có lỗi kiểm thử còn tồn tại.

Không khẳng định phân nhóm, outlier flag, scaling hoặc seasonal feature đã cải thiện forecasting/inventory. CV sample ddof1 và boundary convention được khai báo; đổi quy ước có thể đổi số nhóm. ABC theo đơn vị, chưa có giá. ADI giữ các tuần0đầu/cuối vì không biết listing. IQR là cờ mô tả riêng theo series, không phải lỗi dữ liệu đã xác minh. Thresholds/outlier fences/seasonal factors toàn kỳ không được tái dùng cho modeling.

## Tái chạy

```powershell
.\.venv\Scripts\python.exe scripts/run_eda.py
.\.venv\Scripts\python.exe scripts/verify_eda_notebooks.py
.\.venv\Scripts\python.exe -m pytest -q --junitxml=reports/eda/pytest_results.xml
```

Chỉ dùng build_eda_notebooks.py khi tạo notebook lần đầu; script từ chối ghi đè notebook hiện có để giữ thay đổi người dùng. Sau tái xuất EDA, chạy notebook lại để outputs và artifact hashes đồng bộ. Thống kê descriptive không cần seed vì không lấy mẫu ngẫu nhiên. Phase4chưa bắt đầu.
