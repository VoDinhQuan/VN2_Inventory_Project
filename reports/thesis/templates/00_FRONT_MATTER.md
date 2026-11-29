# XÂY DỰNG HỆ THỐNG HỖ TRỢ QUYẾT ĐỊNH QUẢN LÝ TỒN KHO BÁN LẺ DỰA TRÊN DỰ BÁO ĐA CHÂN TRỜI: NGHIÊN CỨU TRÊN DỮ LIỆU VN2

**Bản thảo nghiên cứu — ngày 29/11/2026.** Tên đề tài trên là đề xuất mô tả nội dung đã triển khai, chưa phải tên được trường phê duyệt.

Trường, khoa, ngành, mã sinh viên, họ tên sinh viên, giảng viên hướng dẫn, khóa học và mẫu bìa: **CHƯA CUNG CẤP**. Chưa có mẫu trường trong `reference/university/`. APA7 là lựa chọn tạm thời. Chưa thể xác nhận font, lề, số trang, mẫu cam đoan, lời cảm ơn hoặc cấu trúc phụ lục theo trường. Không tự soạn chữ ký, lời cam đoan đã ký hoặc kết quả duyệt của giảng viên.

## Tóm tắt

Đồ án xây dựng hệ thống nghiên cứu và hỗ trợ quyết định tồn kho bán lẻ theo tuần trên dữ liệu VN2 gồm {{hist.stores}} cửa hàng, {{hist.products}} sản phẩm và {{hist.pairs}} cặp cửa hàng–sản phẩm thực tế. Lịch sử dài {{hist.weeks}} tuần được audit, chuẩn hóa và tách khỏi bộ kiểm thử chính thức. Phương pháp nối dự báo H1–H3 với mô phỏng mất bán hàng, so sánh baseline, mô hình học chung nhiều chuỗi, các cách xử lý stockout và chính sách đặt hàng.

Trong historical rolling validation, CatBoost masking có scaling đạt MAE {{catboost_mask_scale1.MAE}} đơn vị, so với SBA {{sba.MAE}} đơn vị. Trong tập cấu hình Official Test đã đóng băng, Croston kết hợp order-up-to đạt chi phí {{EXP03.score}} EUR, giảm {{EXP03.cost_reduction}}% so với benchmark {{EXP01.score}} EUR. Tuy nhiên fill rate giảm {{delta.fill}} điểm phần trăm. Các kết quả cho thấy giảm sai số dự báo và giảm chi phí không tương đương cải thiện đồng thời mọi chỉ tiêu.

Hệ thống được hiện thực bằng Python, SQLite và Streamlit, có truy vết nguồn dữ liệu, trạng thái pipeline, giải thích đơn hàng và mô phỏng giả định tách riêng kết quả chính thức. Bộ QA Phase 11 có {{qa.tests}} tests đạt và tái lập historical pipeline trong môi trường mới với dự báo khớp bản gốc. Giới hạn chính gồm doanh số bị giới hạn bởi tồn kho, thời gian kiểm thử ngắn, ngân sách tuning nhỏ và việc Official Test đã có tiếp xúc qua các bước benchmark/kiểm tra kỹ thuật trước đó. Không tuyên bố tính mới toàn cầu hoặc khôi phục chính xác nhu cầu tiềm ẩn.

**Từ khóa:** dự báo nhu cầu; nhu cầu gián đoạn; bán hàng bị giới hạn bởi tồn kho; dự báo đa chân trời; mô phỏng tồn kho; hệ thống hỗ trợ quyết định.

## Thuật ngữ và ký hiệu

| Ký hiệu/thuật ngữ | Giải thích và đơn vị |
|---|---|
| Store–Product / SKU | Cặp cửa hàng–sản phẩm; trong đồ án, đơn vị chuỗi để dự báo và mô phỏng |
| Sales / observed sales | Doanh số quan sát, đơn vị hàng/tuần; khác doanh thu tiền |
| Latent demand | Nhu cầu tiềm ẩn chưa bị giới hạn bởi khả năng cung ứng |
| Stockout / censored sales | Hết hàng / doanh số bị giới hạn bởi khả năng cung ứng |
| Forecast origin, target week, horizon | Tuần quan sát cuối đã biết, tuần đích, khoảng cách dự báo h tuần |
| OOF — out-of-fold predictions | Dự báo ngoài phần dữ liệu dùng fit tại origin tương ứng |
| EDA — exploratory data analysis | Phân tích khám phá dữ liệu |
| Naive, MA, seasonal naive | Dự báo bằng mức gần nhất; trung bình động; dùng cùng kỳ chu kỳ trước |
| SBA — Syntetos–Boylan Approximation | Hiệu chỉnh ước lượng Croston theo Syntetos–Boylan |
| ETS — error, trend, seasonal | Khung sai số–xu hướng–mùa vụ; implementation đồ án chỉ dùng smoothing mức cố định |
| ML, GBDT, HPO | Học máy; cây quyết định tăng cường gradient; tối ưu siêu tham số |
| SHAP — SHapley Additive exPlanations | Phân bổ đóng góp đặc trưng vào dự báo theo phương pháp Shapley; không suy ra nhân quả |
| MAE, RMSE, WAPE, Bias, MASE | Sai số tuyệt đối trung bình; căn sai số bình phương trung bình; tỷ lệ sai số tuyệt đối theo tổng thực tế; độ lệch có dấu; sai số tuyệt đối chuẩn hóa theo naive train |
| Masking, weighting, imputation | Che quan sát trong dữ liệu hiệu dụng/loss; gán trọng số; điền hoặc ước lượng giá trị theo giả định có khai báo |
| Scaling, calibration, ablation | Chuẩn hóa mức; kiểm độ phù hợp xác suất dự báo; đối chứng loại/thay một thành phần |
| Fit, cutoff, inner/outer validation | Huấn luyện; mốc thời gian giới hạn; kiểm định bên trong/bên ngoài phần chọn tham số |
| Cache, artifact, manifest, provenance | Bộ nhớ đệm; tài sản đầu ra; danh mục đóng băng; dấu vết nguồn gốc |
| What-if, UI/UX, DSS | Phân tích giả định; giao diện/trải nghiệm người dùng; hệ thống hỗ trợ quyết định |
| PK, FK, ERD, DFD, STRICT | Khóa chính; khóa ngoại; sơ đồ quan hệ thực thể; sơ đồ luồng dữ liệu; chế độ kiểm kiểu chặt của SQLite |
| Lead time L, review period R | Thời gian giao hàng và chu kỳ xem xét, đơn vị tuần |
| Pipeline, inventory position | Hàng đang vận chuyển theo tuần đến; tồn khả dụng cộng pipeline, không trừ backlog trong lost-sales |
| Lost sales, fill rate | Lượng nhu cầu không phục vụ; tỷ lệ đơn vị được phục vụ trên tổng nhu cầu mô phỏng |
| I, A, U, V, Q | Tồn cuối, hàng nhận, nhu cầu không phục vụ, lượng bán được mô phỏng, lượng đặt; định nghĩa chi tiết ở Chương 4 |
| h_c, p | Chi phí giữ một đơn vị cuối tuần, EUR/đơn vị/tuần; phạt mất bán, EUR/đơn vị |

Các biến toán học được định nghĩa lại tại công thức để tránh lẫn chỉ số tuần. Thuật ngữ “doanh số” trong báo cáo luôn chỉ số đơn vị, không suy ra doanh thu khi không có giá bán.

## Mục lục bản thảo

1. [Tổng quan đề tài](01_TONG_QUAN.md).
2. [Cơ sở lý thuyết và nghiên cứu liên quan](02_CO_SO_LY_THUYET.md).
3. [Phân tích dữ liệu và bài toán nghiệp vụ](03_DU_LIEU_NGHIEP_VU.md).
4. [Phương pháp và mô hình](04_PHUONG_PHAP.md).
5. [Phân tích, thiết kế và xây dựng hệ thống](05_HE_THONG.md).
6. [Thực nghiệm và đánh giá](06_THUC_NGHIEM.md).
7. [Kết luận và hướng phát triển](07_KET_LUAN.md).

[Tài liệu tham khảo](BIBLIOGRAPHY.md), [phụ lục truy vết](APPENDIX_EVIDENCE.md), danh mục bảng/hình tại `TABLE_FIGURE_INDEX.md`. Bản gộp `THESIS_FULL.md` phục vụ đọc và chuyển định dạng; số trang/mục lục tự động chỉ chốt sau khi có template trường.
