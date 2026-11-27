# Nguồn và mức độ kiểm chứng

Kiểm tra ngày 27/11/2026 (Asia/Saigon).

## Cập nhật Phase 6

Các nguồn kỹ thuật chính thức đã kiểm tra: [LightGBM parameters](https://lightgbm.readthedocs.io/en/stable/Parameters.html), [Optuna TPE](https://optuna.readthedocs.io/en/stable/reference/samplers/generated/optuna.samplers.TPESampler.html), [CatBoost SHAP](https://catboost.ai/docs/en/concepts/shap-values?lang=en), [LightGBM contribution API](https://lightgbm.readthedocs.io/en/latest/pythonapi/lightgbm.Booster.html). Số liệu thực nghiệm chỉ lấy từ pipeline local; không lấy kết quả paper hoặc tài liệu thư viện làm kết quả dự án. Optuna5.1.0và dependencies mới được pin riêng requirements-phase6-lock.txt; native SHAP không cần thư viện shap.

## Cập nhật Phase 3

Nguồn số liệu EDA duy nhất: historical_long.parquet đã kiểm chứng SHA-256 với reports/data_audit/summary.json.32bảng/16biểu đồ và docs/EDA_REPORT.md tính từ nguồn này, không lấy thống kê paper làm kết quả dự án, không dùng Official Test/benchmark để EDA.

Nguồn phương pháp (đã kiểm tra ngày27/11/2026):

- Syntetos, A.A., Boylan, J.E., Croston, J.D.(2005), *On the categorization of demand patterns*, JORS56,495–503, [DOI](https://doi.org/10.1057/palgrave.jors.2601841). Publisher abstract và [bản reprint nguyên bài](https://www.researchgate.net/profile/Rob-Hyndman/publication/222105798_A_note_on_the_categorization_of_demand_patterns/links/53eb3d2c0cf28f342f452219/A-note-on-the-categorization-of-demand-patterns.pdf) đã đối chiếu; nội dung PDF thực tế là bài SBC2005 dù tên URL gợi bài khác. Bảng1/Figure3,trang499–500, có ngưỡng xấp xỉ1,32/0,49. Bài so estimator trong giả định cụ thể; không khẳng định segmentation tối ưu cho ML hoặc VN2. Dự án khai báo riêng sampleddof1, equality-high và xử lý undefined.
- Hyndman & Athanasopoulos, *Forecasting: Principles and Practice*, [chương Time series graphics, Autocorrelation](https://otexts.com/fpp3/graphics.html#autocorrelation): nguồn công thức/diễn giải ACF; số liệu ACF trong EDA tính trên VN2 cục bộ.
- XYZ(0,5/1,0), ABCvolume(80%/95%) và Tukeyupperfence1,5IQR được ghi là quy ước phân tích công khai của dự án, không trình bày là ngưỡng tối ưu được học từ VN2 hay trích dẫn mơ hồ. Ties/crossing/DDOF/scope được mô tả trong report và code.

Không tải hoặc sửa thêm tệp trong reference/. Hash nguồn gốc upstream vẫn chưa xác thực ngoài bằng chứng local đã ghi ở Phase0–2.

## Cập nhật Phase 2

Đã chạy nguyên bản official README entry point trên bản copy tạm, lưu stdout/stderr, orders và SHA-256. Benchmark thực tế setup913,8/score4.334,0 EUR khớp số công bố. Simulator riêng qua parity47920ô của benchmark. Xem reports/benchmark/BENCHMARK_REPORT.md, latest_reproduction.json và manifests trong run folder. Đây là kết quả tái lập chính thức, không phải kết quả chọn mô hình đề xuất. Reference vẫn khớp checksum Phase1; chưa có bằng chứng archive/commit upstream bổ sung.

## Ghi nhận tại Phase 1

Đã đọc lại README, ba script và text trích từ toàn bộ 13 trang PDF trong workspace. Chưa xác thực PDF với bản tải arXiv. Đã audit nội dung/domain/missing/khóa của 13 CSV và đối chiếu snapshot; thống kê zero/stockout chỉ trên lịch sử. Kết quả và nguồn cột: DATA_DICTIONARY.md, DATA_QUALITY_REPORT.md và reports/data_audit/. Những mục bên dưới mô tả mức kiểm chứng tại Phase 0, được giữ để truy vết.

Khác biệt ghi nhận: winner report trang 3 ghi not-in-stock khoảng 10,6%, còn historical 157 tuần cục bộ là 11,1832%; chưa biết mẫu số của bài. Trang 3 mô tả dữ liệu mới chỉ gồm demand, trong khi vn2_play.py cung cấp cờ In Stock tới tuần trước vòng quyết định. Ưu tiên source chính thức hiện có; không suy đoán hoặc sửa dữ liệu để khớp bài.

1. README cục bộ: `reference/vn2_original/vn2-inventory-competition/README.md`. Nguồn quy định và số công bố; đã đọc toàn văn.
2. Ba script cùng thư mục: `vn2_simulate.py` (constants, check_order, play_week, score); `vn2_play.py` (cắt in_stock theo sales.columns từng vòng); `vn2_benchmark.py` (mask, MA13, seasonal, coverage4). Đã đọc source, chưa chạy.
3. 13 CSV trong Data/: đã đọc header và khóa, kiểm tra số hàng, độ rộng và checksum. Giá trị nhu cầu test không được phân tích. Audit chất lượng nội dung thuộc Phase 1.
4. [Trang VN2 của SupChains](https://supchains.com/vn2-inventory-competition/): đã mở và đối chiếu quy định, số chuỗi/cửa hàng/sản phẩm và kết quả công bố. Trang hiển thị benchmark/winner làm tròn 4.334/3.763 EUR; README và code ghi chính xác 4.334,0/3.763,2 EUR. Không phải khác biệt quy tắc.
5. [Szabłowski (2026), One Global Model, Many Behaviors…](https://arxiv.org/abs/2601.18919), arXiv:2601.18919v1, nộp 26/01/2026, DOI 10.48550/arXiv.2601.18919. Đã kiểm tra metadata và abstract trên arXiv. `reference/papers/VN2_Winner_Report.pdf` tồn tại và có checksum; chưa trích toàn văn hay xác thực byte-identical với PDF arXiv. Không mô tả PDF đã được rà soát toàn văn.

## Bảng đối chiếu

| Khẳng định | Bằng chứng | Trạng thái |
|---|---|---|
| 67 stores, 297 products, 599 series | Khóa 13 CSV; README | Xác nhận cấu trúc |
| 157 tuần history; 8 tuần test | Header Week 0 và Week 8 | Xác nhận cấu trúc |
| 6 rounds, lead time2, review1 | README, ROUNDS/WEEKS và chuyển pipeline | Xác nhận qua source |
| Holding0,2; shortage1; không phí transit | play_week và constants | Xác nhận qua source |
| Lost sales, không backorder, cung ứng đủ | README và phép chuyển trạng thái | Xác nhận qua source |
| Đơn k đến đầu k+2, score tuần3–8 | README, play_week, SCORED | Xác nhận qua source |
| Benchmark4.334,0; winner3.763,2 | README và RANKING | Số công bố, chưa tái lập |
| Setup913,8 | README | Số công bố, chưa chạy |
| Template Store,Product,0 | Header CSV; check_order chấp nhận một cột lượng đặt | Xác nhận cấu trúc |

## Còn thiếu/cần xác minh

- reference/university/ rỗng: chưa có mẫu luận văn, rubric, quy định trích dẫn hay định dạng trường.
- Chưa có URL tải/archive hash/commit upstream đi kèm bản cục bộ; checksum hiện tại chỉ chứng minh bất biến từ lần audit này, chưa chứng minh nguồn gốc byte-for-byte. Không có LICENSE riêng trong bộ reference hiện có; README ghi free to use và yêu cầu citation. Cần kiểm tra quyền phân phối trước công bố dữ liệu.
- Chưa đối chiếu nội dung snapshot chồng lấn, missing, giá trị âm, cờ không hợp lệ; chưa biết chất lượng dữ liệu.
- Chưa có kiểm chứng runtime benchmark/parity; số công bố không được ghi như kết quả dự án.
- Chưa có yêu cầu nghiệp vụ từ doanh nghiệp thật hay dữ liệu chi phí/giá ngoài giả định VN2.
