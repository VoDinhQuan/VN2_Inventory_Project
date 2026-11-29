# Phụ lục. Data Dictionary đầy đủ

Nguồn nguyên văn: `docs/DATA_DICTIONARY.md`, hash trong artifact_hashes.json; nội dung mô tả schema đã kiểm định, không phải số liệu mới. Chỉ bổ sung caption cho các bảng và điều chỉnh đường link tương đối.

# Data Dictionary — VN2

Đối chiếu: README và ba script chính thức trong `reference/vn2_original/vn2-inventory-competition/`, header và giá trị CSV thực tế. Chi tiết từng cột, vị trí, dtype pandas suy luận và dtype chuẩn hóa: `reports/data_audit/column_schema.csv` (1.657 dòng mô tả cột). Không có nhãn giải mã danh mục hay danh tính doanh nghiệp.

## Khóa, encoding và kiểu dữ liệu

Tất cả 13 CSV dùng dấu phẩy, có header; nội dung byte hiện tại là ASCII, đọc được bằng UTF-8; không có BOM. Khóa wide là `(Store, Product)`, 599 cặp thực tế, không phải mọi kết hợp 67×297. `Store` và `Product` là mã số nguyên ẩn danh, không dùng như đại lượng liên tục. Khóa long là `(Store, Product, date)`.

Reader giữ ô trống thành NA; chuỗi `NA`/`null` không tự đổi thành ô thiếu. Trên bộ hiện tại không có ô thiếu. Numeric parser từ chối chuỗi không hợp lệ, infinity, số âm và đơn vị không nguyên; không làm tròn. Dùng nullable `Int64`, `Float64`, `boolean` để không phải thay NA bằng 0. Mã thiếu hoặc trùng khóa bị từ chối; missing ở giá trị quan sát được giữ nguyên để báo cáo, không impute.

## Sales

**Bảng A.2. Từ điển schema VN2 — phần 1**

Nguồn: `docs/DATA_DICTIONARY.md` và column_schema.csv của Data Audit.

| Cột gốc | Kiểu đọc suy luận → chuẩn hóa | Ý nghĩa/đơn vị |
|---|---|---|
| Store | int64 → Int64 | Mã cửa hàng |
| Product | int64 → Int64 | Mã sản phẩm |
| YYYY-MM-DD | float64 → Int64 | Số đơn vị bán quan sát của tuần bắt đầu thứ Hai; giá trị thực tế đều không âm và nguyên dù CSV được pandas suy luận float |

`Week 0 - 2024-04-08 - Sales.csv`:599×159, gồm2khóa+157tuần, 12/04/2021–08/04/2024. Số 0 là ghi nhận không bán được đơn vị nào; không đồng nghĩa missing hoặc chắc chắn hết hàng. Doanh số quan sát có thể khác cầu tiềm ẩn. VN2 dùng doanh số CSV làm nhu cầu đầu vào simulator; doanh số được simulator phục vụ là biến khác.

**Bảng A.3. Từ điển schema VN2 — phần 2**

Nguồn: `docs/DATA_DICTIONARY.md` và column_schema.csv của Data Audit.

| Snapshot | Tuần lịch | Cột tổng | Ngày cuối |
|---|---:|---:|---|
| Week1 |158|160|2024-04-15|
| Week2 |159|161|2024-04-22|
| Week3 |160|162|2024-04-29|
| Week4 |161|163|2024-05-06|
| Week5 |162|164|2024-05-13|
| Week6 |163|165|2024-05-20|
| Week7 |164|166|2024-05-27|
| Week8 |165|167|2024-06-03|

Mỗi snapshot vẫn bắt đầu12/04/2021 và có599hàng, thêm một tuần vào snapshot trước; không nối dọc các snapshot vì sẽ lặp lại lịch sử. Ngày trong tên file là tuần mới nhất, không phải ngày duy nhất trong file. Phase1 chỉ so schema/domain/khóa/missing và phần chồng lấn, không thống kê nhu cầu các tuần test.

## In Stock

`Week 0 - In Stock.csv`:599×167, 165cột tuần từ12/04/2021 đến03/06/2024, cộng2khóa. Tuần có dtype suy luận bool, chuẩn hóa nullable boolean. `True`: còn hàng cuối tuần; `False`: hết hàng cuối tuần, có thể bị giới hạn doanh số. Cờ có thể sai theo README; không đo lượng cầu mất và không khẳng định thời lượng hết hàng trong tuần.

File mang tên Week0 nhưng chứa cả cờ tương lai. `load_history()` chỉ trả cờ có ngày không quá cutoff≤08/04/2024; không chuyển đổi/đưa giá trị cờ tương lai vào dữ liệu lịch sử. Script chính thức `vn2_play.py` cấp cờ tới tuần trước vòng đặt hàng. Winner report trang3 mô tả chỉ có sales mới trong các vòng; điểm khác biệt về thông tin cờ phải xử lý theo runner chính thức và ghi nhận khi thiết kế thực nghiệm. Phase1 chưa xây feature hay lựa chọn cách xử lý stockout.

## Master

`Week 0 - Master.csv`:599×8; toàn bộ cột int64 suy luận, Int64 chuẩn hóa.

**Bảng A.4. Từ điển schema VN2 — phần 3**

Nguồn: `docs/DATA_DICTIONARY.md` và column_schema.csv của Data Audit.

| Cột | Ý nghĩa đã xác minh |
|---|---|
| Store, Product | Khóa cặp cửa hàng–sản phẩm |
| ProductGroup | Mã nhóm sản phẩm;111giá trị |
| Division | Mã division;47giá trị |
| Department | Mã department;26giá trị |
| DepartmentGroup | Mã nhóm department;6giá trị |
| StoreFormat | Mã StoreFormat của cửa hàng;3giá trị |
| Format | Mã Format của cửa hàng;3giá trị |

README xác nhận đây là hierarchy nhưng không cung cấp tên thật/định nghĩa nghiệp vụ chi tiết của các mã. Kiểm tra quan hệ Product→ProductGroup/Division/Department/DepartmentGroup; ProductGroup→Division→Department→DepartmentGroup và Store→StoreFormat/Format, StoreFormat→Format không phát hiện xung đột. Đây là quan hệ quan sát được, không tự bổ sung level hoặc nhãn. Không có giá, doanh thu, biên lợi nhuận hay địa chỉ cửa hàng. Master không có effective date; sử dụng như thuộc tính tĩnh được cung cấp, chưa chứng minh không thay đổi trong quá khứ.

## Initial State

`Week 0 - 2024-04-08 - Initial State.csv`:599×12; trạng thái ban đầu chung cho mọi policy sau Week0, trước quyết định Week1. Không phải chuỗi snapshot tồn kho doanh nghiệp qua157tuần.

**Bảng A.5. Từ điển schema VN2 — phần 4**

Nguồn: `docs/DATA_DICTIONARY.md` và column_schema.csv của Data Audit.

| Cột ngoài khóa | Kiểu chuẩn hóa | Ý nghĩa trong source chính thức |
|---|---|---|
| Start Inventory | Int64 | Tồn đầu tuần sau nhận hàng trong trạng thái mô phỏng; initial đang là0 |
| Sales | Int64 | Số đơn vị được phục vụ trong trạng thái mô phỏng; initial đang là0 |
| Missed Sales | Int64 | Nhu cầu không được phục vụ, lost sales; initial đang là0 |
| End Inventory | Int64 | Tồn cuối Week0, đầu vào tính Start Inventory Week1 |
| In Transit W+1 | Int64 | Hàng sẽ đến đầu Week1 từ trạng thái initial |
| In Transit W+2 | Int64 | Hàng sẽ đến đầu Week2 từ trạng thái initial |
| Holding Cost | Float64 | EUR lưu kho cuối tuần; initial0 |
| Shortage Cost | Float64 | EUR thiếu hàng tuần; initial0 |
| Cumulative Holding Cost | Float64 | EUR lưu kho lũy kế; initial0 |
| Cumulative Shortage Cost | Float64 | EUR thiếu hàng lũy kế; initial0 |

Cả12cột suy luận int64 trên file hiện tại; bốn cột chi phí chuẩn hóa Float64 vì source tính0,2 EUR/đơn vị. End Inventory từ1đến100; In Transit W+1 đều0; In Transit W+2 từ0đến99. Các trường giao dịch/chi phí bằng0 là giá trị khởi tạo, không dùng chúng để tính lại End Inventory. Không xóa/sửa vì Start−Sales không bằng End trong snapshot khởi tạo. Loader không join snapshot này vào mọi tuần lịch sử; `initial_state=None` nếu gọi cutoff sớm hơn Week0 để tránh lộ trạng thái tương lai.

## Submission Template

`Week 0 - Submission Template.csv`:599×3, cột chính xác `Store,Product,0`; cột `0` int64→Int64, là chỗ đặt lượng đơn. Source `check_order` yêu cầu599dòng đúng thứ tự template, một cột ngoài khóa, số nguyên≥0; tên cột lượng không bắt buộc phải là `0` khi nộp. Phase1 chỉ đọc template, không phát sinh đơn. Bảng long sắp theo khóa/ngày nên phải reindex về template trước khi xuất đơn ở giai đoạn sau.

## Dữ liệu lịch sử long đã xuất

`data/processed/historical_long.parquet` và `.csv`:94.043hàng×15cột. Parquet giữ dtype; CSV cần parse lại date/nullable khi đọc. Các cột:

**Bảng A.6. Từ điển schema VN2 — phần 5**

Nguồn: `docs/DATA_DICTIONARY.md` và column_schema.csv của Data Audit.

| Cột | Kiểu | Nguồn/ý nghĩa |
|---|---|---|
| Store, Product | Int64 | Khóa gốc |
| date | datetime64[us] | Ngày thứ Hai từ header, không timezone |
| sales | Int64 | Giá trị Sales gốc, không impute/scale |
| in_stock | boolean nullable | Cờ gốc cùng cặp và tuần |
| ProductGroup, Division, Department, DepartmentGroup, StoreFormat, Format | Int64 | Join Master many-to-one bằng cả2khóa |
| sales_missing | bool | sales là NA, không phải sales=0 |
| in_stock_missing | bool | in_stock là NA |
| suspected_censored | boolean nullable | in_stock=False; giữ NA nếu cờ chưa biết, không phải nhãn cầu mất thực |
| split | string | Luôn `historical` trong file này |

Join sales–flag one-to-one bằng Store/Product/date, rồi join Master many-to-one bằng Store/Product; sai coverage/duplicate sẽ báo lỗi. Không sinh tích Descartes. Các cờ cùng tuần là dữ liệu audit, chưa phải feature dùng dự báo cho chính tuần đó; cần lùi theo as-of khi xây feature Phase4.

## API và ranh giới test

`VN2DataLoader(DataConfig(data_dir=...)).load_history(as_of='2024-04-08')` trả HistoricalData, không mở file Sales Week1–8. `load_official_test()` mặc định PermissionError; chỉ khi truyền `allow_official_test=True` mới đọc8tuần riêng thành `simulation_input_demand` và `split=official_test`. API này phục vụ đánh giá về sau, không được pipeline Phase1 gọi. Đây là rào chắn sử dụng, không phải kiểm soát bảo mật filesystem. Không có file test long được xuất trong Phase1.
