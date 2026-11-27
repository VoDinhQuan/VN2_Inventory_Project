# Báo cáo chất lượng dữ liệu — Phase 1

Ngày27/11/2026, Asia/Saigon. Số liệu trong báo cáo lấy từ `reports/data_audit/summary.json` và các CSV cùng thư mục; checksum nguồn và đầu ra nằm trong JSON. Phạm vi là audit và data loading, chưa có kết quả mô hình/chính sách.

## Kết quả lịch sử

| Chỉ tiêu | Kết quả |
|---|---:|
| Cửa hàng / sản phẩm / cặp thực tế |67 / 297 / 599|
| Số tuần |157|
| Phạm vi |12/04/2021–08/04/2024|
| Số quan sát long |94.043|
| Sales thiếu / âm / không nguyên |0 / 0 / 0|
| Sales bằng0 |40.614 (43,1866%)|
| Sales dương |53.429|
| In Stock thiếu / sai boolean |0 / 0|
| In Stock=False |10.517 (11,1832%)|
| Series có toàn bộ sales=0 |0|

Không tự điền thiếu, xóa outlier, sửa số0 hay làm tròn. Sales gốc biểu diễn float trong pandas suy luận nhưng mọi giá trị thực tế là số nguyên hữu hạn; chuyển nullable Int64 giữ nguyên lượng.

| Trạng thái lịch sử | In Stock=True | In Stock=False |
|---|---:|---:|
| Sales=0 |30.097|10.517|
| Sales>0 |53.429|0|

Vì30.097ô doanh số0vẫn có cờ còn hàng, việc thay mọi số0bằng missing sẽ làm sai dữ liệu. Ngược lại, ô trống là chưa biết giá trị, không được coi là0. Có0ô missing trong bộ hiện tại, nhưng loader đã được kiểm thử với ô trống và giữ NA qua wide→long. Quan hệ False→sales0chỉ là quan sát trong dataset này; không suy ra cầu tiềm ẩn hoặc khẳng định mọi tuần đó có cầu mất.

Winner report trang3 nói tỷ lệ not-in-stock khoảng10,6%; audit chỉ trên157tuần lịch sử của bộ cục bộ cho11,1832%. Chưa xác định mẫu số/phạm vi tạo ra10,6%; giữ kết quả thực tế11,1832%, không điều chỉnh dữ liệu và không mở rộng tính tỷ lệ trên test để tìm cách khớp số công bố.

## Kiểm tra toàn bộ tệp

Cả13CSV có599hàng,599khóa duy nhất,67stores,297products, cùng tập khóa và cùng thứ tự template. Không có missing cell, duplicate record hoặc duplicate key. Không có giá trị numeric không hợp lệ, infinity, âm hoặc số đơn vị/code không nguyên; In Stock chỉ có True/False. Không thiếu file bắt buộc, không cột trùng hoặc dòng sai số trường. Toàn bộ byte CSV là ASCII tương thíchUTF-8; không có BOM.

| File | Byte | Cột | Tuần | Ngày cuối |
|---|---:|---:|---:|---|
| Week0 Initial State |16.775|12|—|Snapshot08/04/2024|
| Week0 Sales |388.149|159|157|08/04/2024|
| Week0 In Stock |511.077|167|165|03/06/2024|
| Week0 Master |18.365|8|—|Tĩnh, không effective date|
| Week0 Submission Template |5.770|3|—|Không có trục thời gian|
| Week1 Sales |390.595|160|158|15/04/2024|
| Week2 Sales |393.044|161|159|22/04/2024|
| Week3 Sales |395.487|162|160|29/04/2024|
| Week4 Sales |397.954|163|161|06/05/2024|
| Week5 Sales |400.407|164|162|13/05/2024|
| Week6 Sales |402.847|165|163|20/05/2024|
| Week7 Sales |405.295|166|164|27/05/2024|
| Week8 Sales |407.733|167|165|03/06/2024|

Header Sales/In Stock liên tục thứHai, cách7ngày. Phần dữ liệu chồng lấn của8cặp snapshot liên tiếp có0ô khác biệt; không nhân đôi lịch sử bằng cách nối snapshot. Mười quan hệ phụ thuộc hierarchy đã kiểm tra có0mã xung đột (`hierarchy_consistency.csv`). Điều này chưa chứng minh các mã không đổi trong lịch sử vì Master không có ngày hiệu lực.

## Tách official test

File Week1–8là snapshot lũy kế, không chỉ có một cột mới. Pipeline chỉ kiểm tra schema, domain, missing, khóa, thời gian và equality phần chồng lấn. Không xuất tổng/mean/min/max/zero ratio/stockout ratio hay biểu đồ nhu cầu test; không dùng test để chọn mô hình. Flags tương lai cũng không xuất trong lịch sử. Các bảng schema có số missing theo cột để kiểm tra tính toàn vẹn, không phải phân tích nhu cầu.

Historical chỉ từ Sales Week0; In Stock cắt tới cùng cutoff trước chuyển đổi kiểu giá trị. Test API yêu cầu opt-in riêng. Test chống leakage đã chứng minh history không cần file Sales Week1–8và thay đổi giá trị cờ tương lai không ảnh hưởng history. Initial State Week0không được trả ở cutoff trước Week0. Không chạy Official Test/simulator.

## Bằng chứng và tái lập

- `file_inventory.csv`:13tệp, byte/encoding/hash/schema, khóa và đếm lỗi toàn vẹn.
- `column_schema.csv`:1.657mô tả cột gốc, vị trí, dtype suy luận/chuẩn hóa và missing.
- `key_consistency.csv`:tập/thứ tự khóa so template cho13tệp.
- `snapshot_consistency.csv`:calendar và mismatch phần chồng lấn cho8vòng.
- `historical_series_quality.csv`:599cặp với số tuần/missing/zero/False; không chứa test.
- `historical_zero_stockout.csv`:bảng chéo lịch sử ở trên.
- `hierarchy_consistency.csv`:10quan hệ mã và số xung đột.
- `summary.json`:thống kê,11checks, run time, môi trường, hash code/nguồn/đầu ra; Git revision là null vì repo chưa có commit.
- `pytest_results.xml`:kết quả pytest thật; notebook có outputs sau chạy5code cells.
- `data/processed/historical_long.csv` và `.parquet`:94.043×15, cùng quan sát gốc. Bản processed có thể tái tạo và đang được .gitignore loại khỏi Git; không cần copy lại reference sang raw.

11/11checksđạt, bao gồm hash reference không đổi so Phase0và trước/sau chạy; input tại đường dẫn cấu hình không đổi.31testđạt,0fail,0skipở lần chạy hoàn tất. Test gồm parsing/nullable/zero, lỗi schema/header/khóa/calendar/numeric, join lệch thứ tự, orphan/duplicate, tách thời gian/test, wide–long roundtrip, checksum và pipeline integration. Fixture lỗi chỉ nằm trong thư mục tạm để kiểm thử, không thay dữ liệu VN2 bị thiếu.

Lệnh chạy từ root dự án:

```powershell
.\.venv\Scripts\python.exe scripts/run_data_audit.py
.\.venv\Scripts\python.exe -m pytest -q --junitxml=reports/data_audit/pytest_results.xml
.\.venv\Scripts\python.exe scripts/verify_phase1_notebook.py
```

CLI có `--data-dir`, `--report-dir`, `--processed-dir`; `VN2_DATA_DIR` đổi nguồn mặc định. Default paths tính từ vị trí source, không từ cwd, không hardcode đường dẫn máy. CLI báo lỗi nếu thiếu file hoặc vi phạm schema/domain, không tạo dữ liệu thế chỗ. Với lỗi schema phải sửa nguồn/ý nghĩa ở quyết định nghiệp vụ riêng, không tự sửa trong loader.

## Giới hạn và lưu ý bảo vệ

Không có missing/duplicate/domain error không đồng nghĩa dữ liệu phản ánh đúng cầu không ràng buộc. Cờ có thể sai; chưa có audit ngữ nghĩa từ nhà bán lẻ. Initial State là trạng thái khởi tạo, các trường giao dịch bằng0không được ép thỏa phương trình tồn kho của một tuần đã chạy. Không có nhãn thực cho lost demand hoặc dữ liệu giá để phân nhóm ABC theo giá trị.

Đã đọc README, ba script và text trích từ13trang PDF winner report. Công cụ đọc PDF `pypdf7.2.0` được cài riêng trong thư mục tạm hệ thống để đọc tài liệu, không thêm vào venv/lock, không phải dependency pipeline. PDF không được thực thi. Chưa kiểm chứng PDF byte-identical với arXiv. Notebook chạy thành công; thư viện notebook có cảnh báo runtime Windows/kernel nhưng không có cell lỗi.

Lần chạy phát triển đầu có lỗi gọi `st_size()` thay vì thuộc tính `st_size`, đã sửa. Lần pytest đầu30pass/1faildo kỳ vọng nhầm tổng số cột1832; tính độc lập12+167+8+3+Σ(159..167)=1657đã sửa, không sửa dữ liệu để testpass. Không còn lỗi kiểm thử ở lần hoàn tất.

Phase1đạt phạm vi yêu cầu. Phase2benchmark/parity chưa bắt đầu. Các tài liệu trường, nguồn archive/commit upstream và kiểm chứng hiệu quả dự báo vẫn còn thiếu như status đã ghi.
