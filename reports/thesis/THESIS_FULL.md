# XÂY DỰNG HỆ THỐNG HỖ TRỢ QUYẾT ĐỊNH QUẢN LÝ TỒN KHO BÁN LẺ DỰA TRÊN DỰ BÁO ĐA CHÂN TRỜI: NGHIÊN CỨU TRÊN DỮ LIỆU VN2

**Bản thảo nghiên cứu — ngày 29/11/2026.** Tên đề tài trên là đề xuất mô tả nội dung đã triển khai, chưa phải tên được trường phê duyệt.

Trường, khoa, ngành, mã sinh viên, họ tên sinh viên, giảng viên hướng dẫn, khóa học và mẫu bìa: **CHƯA CUNG CẤP**. Chưa có mẫu trường trong `reference/university/`. APA7 là lựa chọn tạm thời. Chưa thể xác nhận font, lề, số trang, mẫu cam đoan, lời cảm ơn hoặc cấu trúc phụ lục theo trường. Không tự soạn chữ ký, lời cam đoan đã ký hoặc kết quả duyệt của giảng viên.

## Tóm tắt

Đồ án xây dựng hệ thống nghiên cứu và hỗ trợ quyết định tồn kho bán lẻ theo tuần trên dữ liệu VN2 gồm 67 cửa hàng, 297 sản phẩm và 599 cặp cửa hàng–sản phẩm thực tế. Lịch sử dài 157 tuần được audit, chuẩn hóa và tách khỏi bộ kiểm thử chính thức. Phương pháp nối dự báo H1–H3 với mô phỏng mất bán hàng, so sánh baseline, mô hình học chung nhiều chuỗi, các cách xử lý stockout và chính sách đặt hàng.

Trong historical rolling validation, CatBoost masking có scaling đạt MAE 2,0189 đơn vị, so với SBA 2,0355 đơn vị. Trong tập cấu hình Official Test đã đóng băng, Croston kết hợp order-up-to đạt chi phí 4.012,4 EUR, giảm 7,4204% so với benchmark 4.334,0 EUR. Tuy nhiên fill rate giảm 9,4618 điểm phần trăm. Các kết quả cho thấy giảm sai số dự báo và giảm chi phí không tương đương cải thiện đồng thời mọi chỉ tiêu.

Hệ thống được hiện thực bằng Python, SQLite và Streamlit, có truy vết nguồn dữ liệu, trạng thái pipeline, giải thích đơn hàng và mô phỏng giả định tách riêng kết quả chính thức. Bộ QA Phase 11 có 218 tests đạt và tái lập historical pipeline trong môi trường mới với dự báo khớp bản gốc. Giới hạn chính gồm doanh số bị giới hạn bởi tồn kho, thời gian kiểm thử ngắn, ngân sách tuning nhỏ và việc Official Test đã có tiếp xúc qua các bước benchmark/kiểm tra kỹ thuật trước đó. Không tuyên bố tính mới toàn cầu hoặc khôi phục chính xác nhu cầu tiềm ẩn.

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


---

# Chương 1. Tổng quan đề tài

## 1.1. Lý do chọn đề tài và bối cảnh

Quyết định đặt hàng bán lẻ phải được đưa ra trước khi biết nhu cầu trong thời gian hàng về. Đặt ít có thể làm mất bán hàng; đặt nhiều làm tăng tồn và chi phí giữ hàng. Bài toán càng khó khi cùng một sản phẩm có quy mô và tần suất bán khác nhau giữa cửa hàng. Vì vậy, chất lượng dự báo cần được xem xét cùng tác động của chính sách đặt hàng, thay vì chỉ trình bày một chỉ số sai số tổng hợp.

Đồ án chọn VN2 vì bộ dữ liệu và simulator công khai cung cấp quy tắc thực nghiệm có thể đối chiếu. [SupChains (n.d.)](BIBLIOGRAPHY.md#supchainsnd) mô tả cuộc thi đặt hàng theo tuần trên dữ liệu nhà bán lẻ ẩn danh. Đồ án không sử dụng thống kê thị trường chưa xác minh để suy rộng về quy mô ngành, cũng không xác định danh tính doanh nghiệp. Bối cảnh bán lẻ ở đây là vấn đề quản trị nhu cầu–tồn kho được phản ánh trong bài toán VN2, không phải khảo sát doanh nghiệp Việt Nam.

## 1.2. Vấn đề nghiên cứu

Có ba khó khăn nối tiếp nhau. Thứ nhất, sales quan sát có thể thấp hơn nhu cầu tiềm ẩn khi hết hàng; số0 cũng có thể là một tuần không phát sinh bán hàng hoặc không có nhu cầu. Thứ hai, độ trễ giao hàng làm cho quyết định hiện tại phải dùng dự báo nhiều tuần, đồng thời xét hàng đang vận chuyển. Thứ ba, lựa chọn mô hình có sai số nhỏ không tự xác định chính sách có chi phí thấp và mức phục vụ phù hợp. Một hệ thống thiếu kiểm soát thời gian, nguồn dữ liệu hoặc trạng thái kho có thể tạo kết quả nhìn hợp lý nhưng không hợp lệ.

Từ đó, vấn đề trung tâm được đặt ra: làm thế nào xây dựng một quy trình có thể kiểm chứng từ dữ liệu bán hàng tới đề xuất đặt hàng, đồng thời trình bày trung thực đánh đổi giữa độ chính xác, chi phí và mức phục vụ?

## 1.3. Mục tiêu và câu hỏi nghiên cứu

Mục tiêu tổng quát là xây dựng, kiểm chứng và hiện thực hóa hệ thống hỗ trợ quyết định tồn kho theo điều kiện VN2. Các mục tiêu cụ thể gồm audit và chuẩn hóa dữ liệu; tạo đặc trưng an toàn theo thời gian; so sánh dự báo; xác minh simulator; lựa chọn tham số trên lịch sử; lưu nguồn và kết quả; cung cấp giao diện tra cứu, giải thích và What-if.

**Bảng 1.1. Câu hỏi nghiên cứu và phép kiểm tra dự kiến**

| Mã | Câu hỏi nghiên cứu | Bằng chứng dùng trả lời |
|---|---|---|
| RQ1 | Lịch sử VN2 có đặc điểm gián đoạn, chênh lệch quy mô và giới hạn quan sát nào cần xét? | Data Audit, EDA và cross-tab zero–flags |
| RQ2 | Global ML đa chân trời có cải thiện accuracy so với baseline trên validation cùng thời điểm không? | OOF cùng keys, MAE/RMSE/WAPE/Bias theo H và nhóm |
| RQ3 | Masking và dynamic scaling có mang lại cải thiện nhất quán không? | Các cặp ablation cùng family/policy, không thay SKU |
| RQ4 | Accuracy tốt hơn có dẫn tới cost và fill rate tốt hơn đồng thời không? | Forecast metrics, simulator parity và bảng policy/official cost–service |
| RQ5 | Hệ thống có truy vết, tái lập và hoạt động đúng trong phạm vi đồ án không? | Manifest, SQLite reconciliation, tests, sandbox tái lập và dashboard smoke |

Nguồn: thiết kế nghiên cứu của đồ án, ánh xạ với `docs/EXPERIMENT_PROTOCOL.md`, các protocol Phase 6–8 và QA Phase 11. Đây là câu hỏi tổng hợp cho báo cáo từ các thí nghiệm đã thực hiện; không mô tả bảng này như một đăng ký nghiên cứu có trước mọi quan sát EDA.

## 1.4. Đối tượng, phạm vi và đơn vị phân tích

Đối tượng là 599 chuỗi Store–Product thực tế, không phải tích mọi cửa hàng với mọi sản phẩm. Lịch sử 157 tuần gồm 94.043 quan sát từ12/04/2021 đến08/04/2024. Official Test gồm tám tuần sau lịch sử, sáu lần đặt và sáu tuần tính điểm. Forecast nhắm doanh số quan sát H1–H3; simulator coi sales CSV là nhu cầu đầu vào theo quy tắc VN2. Hai tầng này không chứng minh dự báo được nhu cầu tiềm ẩn ngoài đời.

Các phương pháp chính đã triển khai là baseline, LightGBM/CatBoost, quantile LightGBM, chính sách hữu hạn và mô phỏng lost sales. Không thuộc phạm vi: ERP, thanh toán, quản lý khách hàng, đơn hàng thương mại thật, tối ưu giá, chứng nhận triển khai production và Monte Carlo chưa triển khai. Chi phí tiền tệ trong kết quả là chi phí mô phỏng theo EUR được VN2 quy định, không phải tổng chi phí kế toán doanh nghiệp.

## 1.5. Phương pháp và đóng góp

Nghiên cứu kết hợp phân tích dữ liệu, thực nghiệm có kiểm soát thời gian và xây dựng phần mềm. Dữ liệu được audit trước khi đặc trưng hóa. Historical expanding-window validation phục vụ chọn phương pháp; simulator được so cùng đơn với source chính thức. Configuration/model hashes được đóng băng trước replay hoàn chỉnh. Software QA dùng giá trị tính độc lập, thay đổi dữ liệu tương lai và tái lập trong môi trường mới.

Đóng góp là sự tích hợp có truy vết và đánh giá theo quyết định, không phải sáng tạo LightGBM, CatBoost, Croston hoặc định lý tồn kho mới. Việc ML có thể không thắng baseline, và việc giảm cost có thể làm giảm fill rate, được coi là kết quả cần giải thích. Hạn chế prior exposure của test được công khai thay vì gọi test hoàn toàn chưa thấy. Phân biệt tham khảo, tái lập và hiện thực riêng được làm rõ ở Chương 2 và Chương 4.

## 1.6. Bố cục báo cáo

Chương 2 thiết lập khái niệm và giới hạn lý thuyết. Chương 3 xác định dữ liệu thực sự cho phép kết luận gì. Chương 4 chuyển các điều kiện đó thành pipeline và công thức quyết định. Chương 5 mô tả phần mềm hiện thực phương pháp. Chương 6 đánh giá kết quả và độ tin cậy. Chương 7 trả lời từng RQ, tổng hợp đóng góp và hướng phát triển. Cấu trúc này nối bằng chứng dữ liệu với quyết định vận hành và giới hạn suy rộng.


---

# Chương 2. Cơ sở lý thuyết và nghiên cứu liên quan

## 2.1. Dự báo nhu cầu và chuỗi thời gian

Dự báo nhu cầu (demand forecasting) là ước lượng lượng cầu tương lai từ thông tin hiện có. Chuỗi thời gian (time series) là dãy quan sát có thứ tự, vì vậy một quan sát tương lai không được dùng để tạo đầu vào cho dự báo quá khứ. Xu hướng mô tả thay đổi mức dài hạn; mùa vụ mô tả mẫu lặp theo lịch; tự tương quan mô tả quan hệ của chuỗi với các độ trễ. [Hyndman và Athanasopoulos (2021)](BIBLIOGRAPHY.md#hyndman2021) là nguồn nền tảng về các khái niệm và đánh giá dự báo. Trong đồ án, các mẫu này phải được kiểm tra theo chuỗi, không suy từ tổng hệ thống sang từng SKU.

Với chuỗi i và origin t là tuần hoàn tất, dự báo trực tiếp đa chân trời dùng các hàm riêng:

\[
\widehat y_{i, t+h\mid t}=f_h(X_{i, t}),\quad h\in\{1,2,3\}. \tag{2.1}
\]

Ở đây \(X_{i, t}\) chỉ gồm thông tin biết đến t; \(y\) có đơn vị hàng/tuần. Khác với dự báo đệ quy, H2 không bắt buộc dùng đầu ra H1 làm giá trị quan sát thay thế. Các estimator có thể học chung nhiều chuỗi nhưng tách theo h. “Học chung” không có nghĩa trộn ngẫu nhiên các tuần train và test.

## 2.2. Nhu cầu gián đoạn và baseline

Nhu cầu gián đoạn (intermittent demand) có nhiều kỳ bằng 0 và các lần phát sinh dương cách nhau. Croston tách lượng bán dương và khoảng cách giữa các lần dương ([Croston,1972](BIBLIOGRAPHY.md#croston1972)). Gọi j là lần phát sinh dương thứ j, \(z_j\) là lượng, \(p_j\) là khoảng cách tính bằng tuần. Với hệ số \(0<\alpha<1\):

\[
\widehat z_j=\alpha z_j+(1-\alpha)\widehat z_{j-1},\qquad
\widehat p_j=\alpha p_j+(1-\alpha)\widehat p_{j-1},\quad
\widehat y=\widehat z_j/\widehat p_j. \tag{2.2}
\]

Ước lượng giữ nguyên giữa các lần dương; không tự suy rằng sản phẩm đã ngừng bán sau một chuỗi zero dài. SBA — Syntetos–Boylan Approximation — hiệu chỉnh bằng \((1-\alpha/2)\widehat y\) trong hiện thực đồ án, tham khảo [Syntetos và Boylan (2005)](BIBLIOGRAPHY.md#sba2005). Khởi tạo và hành vi all-zero phải được nêu vì ảnh hưởng kết quả hữu hạn; chi tiết code ở Chương 4.

Naive dùng tuần cuối; moving average là trung bình cửa sổ gần nhất; seasonal naive dùng cùng vị trí của chu kỳ trước. San bằng mũ mức đơn cập nhật \(\ell_t=\alpha y_t+(1-\alpha)\ell_{t-1}\). Hiện thực `ets_ann` ở đây chỉ là baseline mức với alpha cố định, không phải thủ tục tự chọn và fit toàn bộ họ mô hình ETS.

## 2.3. Censoring, hết hàng và giới hạn quan sát

Trong mô hình giản lược, doanh số quan sát \(Y=\min(D, A)\), với D là nhu cầu tiềm ẩn và A là lượng có thể bán trong kỳ. Khi hết hàng, Y chỉ là cận dưới của D. Tuy nhiên cờ còn hàng cuối tuần không cho biết toàn bộ diễn biến A trong tuần, lượng khách bỏ đi hay nguyên nhân không mua. Do đó Y=0 không đủ để kết luận D=0 hoặc stockout.

Masking loại một phần nhãn nghi bị giới hạn khỏi loss; weighting giảm trọng số; historical imputation dùng quá khứ để tạo proxy. Các thao tác này thay đổi giả định học, không tạo thêm quan sát cầu thật. Imputation có thể sai nếu giai đoạn donor khác mức cầu hiện tại. Đánh giá trên sales quan sát cũng không trực tiếp đo sai số so với D chưa biết. Trong simulator VN2, YCSV được quy định làm nhu cầu đầu vào; đó là quy ước thực nghiệm cần tách khỏi hiện tượng kinh tế trên.

## 2.4. Học máy, LightGBM và CatBoost

Học máy (machine learning) ước lượng quan hệ giữa đặc trưng và nhãn từ dữ liệu. Gradient boosting cộng dần cây để cải thiện hàm mất mát:

\[
F_m(x)=F_{m-1}(x)+\eta b_m(x), \quad \eta>0. \tag{2.3}
\]

\(b_m\) là cây bổ sung ở vòng m, \(\eta\) là learning rate. Số cây và độ phức tạp cây điều chỉnh khả năng khớp; nhiều cây không tự bảo đảm tổng quát hóa tốt hơn. Bài LightGBM của [Ke và cộng sự (2017)](BIBLIOGRAPHY.md#ke2017) trình bày một bộ thuật toán cây tăng cường hiệu quả. Trong đồ án, dùng implementation LightGBM và tham số theo [tài liệu chính thức](BIBLIOGRAPHY.md#lgbmdocs), không nhận công tối ưu thư viện; không tuyên bố đã bật mọi kỹ thuật trong paper như GOSS.

[Prokhorenkova và cộng sự (2018)](BIBLIOGRAPHY.md#prok2018) mô tả CatBoost với các cơ chế categorical và ordered boosting. Đồ án truyền mã danh mục bằng native categorical interface theo [tài liệu CatBoost](BIBLIOGRAPHY.md#catdocs), không coi hiệu số mã cửa hàng có ý nghĩa số học. Code không đặt `boosting_type=Ordered`, nên không được trình bày mọi estimator đã chạy như một thử nghiệm riêng cho ordered boosting. Dù dùng CatBoost, cutoff thời gian vẫn phải được pipeline kiểm soát.

Global model học nhiều Store–Product trong cùng estimator, tạo khả năng dùng chung quy luật. Dynamic scaling chia giá trị theo mức quá khứ riêng chuỗi để giảm chênh lệch quy mô. Đây là lựa chọn có đánh đổi; có thể làm mất thông tin quy mô hoặc khuếch đại chuỗi nhỏ nếu không có cận bảo vệ. Tác dụng phải được đo bằng ablation, không suy từ tên kỹ thuật.

## 2.5. Dự báo phân vị và newsvendor

Phân vị điều kiện q mô tả ngưỡng mà xác suất biến đích không vượt ngưỡng đó ít nhất bằng q. Hồi quy phân vị tối thiểu hóa pinball loss; nền tảng hồi quy phân vị được trình bày bởi [Koenker và Bassett (1978)](BIBLIOGRAPHY.md#koenker1978):

\[
\rho_q(u)=\max(qu,(q-1)u),\quad u=y-\widehat Q_q,\quad 0<q<1. \tag{2.4}
\]

\(\widehat Q_q\) là dự báo phân vị, u có đơn vị hàng. Nếu fit từng q độc lập, có thể xảy ra quantile crossing, tức phân vị thấp lại lớn hơn phân vị cao. Sắp lại thứ tự là hậu xử lý được dùng trong đồ án; không tự chứng minh calibration. Coverage là tỷ lệ \(y\le\widehat Q_q\), khác fill rate vì fill rate phụ thuộc cả tồn kho và chính sách.

Bài toán newsvendor một kỳ cân bằng phạt dư và thiếu. Nếu \(C_o>0\) là chi phí dư một đơn vị, \(C_u>0\) là chi phí thiếu và F là phân phối nhu cầu biết trước, nghiệm mức tồn thỏa \(S^*=F^{-1}(C_u/(C_u+C_o))\) với quy ước phân vị tổng quát ([MIT OpenCourseWare, 2014](BIBLIOGRAPHY.md#mit2014)). Công thức giả định một kỳ và cấu trúc chi phí phù hợp; không phải nghiệm tối ưu mặc nhiên của nhiều tuần lost sales có pipeline. Vì vậy không ép quantile của VN2 bằng critical ratio rồi gọi là tối ưu toàn cục.

## 2.6. Quản trị tồn kho và predict-then-optimize

Lead time là thời gian từ đặt tới nhận; review period là khoảng cách giữa lần xem xét. Vị thế tồn kho (inventory position) bằng on-hand cộng hàng đang về trong hệ thống lost-sales không backlog. Order-up-to đặt để tiến tới mức mục tiêu S; safety stock là phần đệm trước bất định. Cần phân biệt cách trừ inventory position với cách dự phóng lượng còn trước tuần nhận, vì không phải toàn bộ hàng đang về đều sẵn sàng trong mỗi tuần lead time.

Predict-then-optimize là dự báo trước rồi chuyển dự báo thành quyết định bằng mô hình chi phí/ràng buộc. Hàm dự báo học từ sales, còn rule đặt hàng dùng tồn và pipeline. Hai lớp có mục tiêu khác nhau, nên accuracy tốt hơn không suy ra mọi cost tốt hơn. Monte Carlo có thể xấp xỉ chi phí kỳ vọng trên các kịch bản nhu cầu; **đồ án chưa triển khai**, không có kết quả scenario/convergence để trình bày.

## 2.7. Nghiên cứu liên quan và khoảng trống trong phạm vi đồ án

**Bảng 2.1. Nguồn tham khảo, nội dung tiếp thu và phần đồ án thực hiện**

| Nguồn | Nội dung liên quan | Phân biệt với đóng góp đồ án |
|---|---|---|
| Croston; Syntetos–Boylan; SBC | Nhu cầu gián đoạn, hiệu chỉnh và phân nhóm | Tự hiện thực/test trên VN2, không sáng tạo thuật toán |
| Hyndman–Athanasopoulos | Baseline và tư duy đánh giá chuỗi thời gian | Thiết kế origin/target và metric theo protocol cục bộ |
| Ke et al.; Prokhorenkova et al. | Các họ mô hình boosting | Dùng thư viện, không tái tạo thuật toán mức thấp |
| SupChains/VN2 | Dữ liệu, rule, benchmark và simulator | Tái lập benchmark; simulator riêng được parity, không nhận là rule mới |
| Szabłowski | Global forecast, scaling và dự phóng tồn | Tham khảo ý tưởng; không tái lập nguyên winner model/policy |

Nguồn: các tài liệu liên kết trong chương và `BIBLIOGRAPHY.md`.

[Szabłowski (2026)](BIBLIOGRAPHY.md#szablowski2026) báo cáo giải pháp thắng VN2 theo hai giai đoạn, nhấn mạnh scaling, stockout và quyết định theo chi phí. Đồ án chỉ tiếp thu hướng tiếp cận; các grid, baseline, lớp kiểm chứng, database và DSS là hiện thực riêng. Không sao chép cấu trúc bài hoặc gán score đội thắng cho mô hình của mình. Khác biệt lớn là ngân sách tuning hạn chế và không có chính sách cost-aware hoàn chỉnh tương đương winner.

Khoảng trống được xử lý là nhu cầu **kiểm chứng và tích hợp trong đồ án này**: so forecast và inventory trên cùng keys, theo dõi leakage/time alignment, trình bày cost–service và lưu provenance tới giao diện. Đây không phải kết luận rằng thế giới chưa có hệ thống tương tự. Chương 3 chuyển nền tảng này sang các đặc điểm dữ liệu cụ thể.


---

# Chương 3. Phân tích dữ liệu và bài toán nghiệp vụ

## 3.1. Nguồn gốc, cấu trúc và provenance

Bộ VN2 cục bộ đi kèm README, source benchmark/replay/simulator, CSV và winner report. Nguồn công khai được đối chiếu với [SupChains (n.d.)](BIBLIOGRAPHY.md#supchainsnd). Reference được giữ nguyên, SHA-256 trước/sau các phase; checksum chứng minh bất biến cục bộ, chưa chứng minh archive upstream byte-identical. Dữ liệu thuộc nhà bán lẻ ẩn danh; không có thông tin khách hàng, giá bán, doanh thu hoặc địa chỉ cửa hàng để suy đoán.

**Bảng 3.1. Schema các CSV gốc**

| Tệp | Dòng | Cột | Tuần | Encoding |
| --- | --- | --- | --- | --- |
| Week 0 - 2024-04-08 - Initial State.csv | 599 | 12 | 0 | ASCII (UTF-8 compatible) |
| Week 0 - 2024-04-08 - Sales.csv | 599 | 159 | 157 | ASCII (UTF-8 compatible) |
| Week 0 - In Stock.csv | 599 | 167 | 165 | ASCII (UTF-8 compatible) |
| Week 0 - Master.csv | 599 | 8 | 0 | ASCII (UTF-8 compatible) |
| Week 0 - Submission Template.csv | 599 | 3 | 0 | ASCII (UTF-8 compatible) |
| Week 1 - 2024-04-15 - Sales.csv | 599 | 160 | 158 | ASCII (UTF-8 compatible) |
| Week 2 - 2024-04-22 - Sales.csv | 599 | 161 | 159 | ASCII (UTF-8 compatible) |
| Week 3 - 2024-04-29 - Sales.csv | 599 | 162 | 160 | ASCII (UTF-8 compatible) |
| Week 4 - 2024-05-06 - Sales.csv | 599 | 163 | 161 | ASCII (UTF-8 compatible) |
| Week 5 - 2024-05-13 - Sales.csv | 599 | 164 | 162 | ASCII (UTF-8 compatible) |
| Week 6 - 2024-05-20 - Sales.csv | 599 | 165 | 163 | ASCII (UTF-8 compatible) |
| Week 7 - 2024-05-27 - Sales.csv | 599 | 166 | 164 | ASCII (UTF-8 compatible) |
| Week 8 - 2024-06-03 - Sales.csv | 599 | 167 | 165 | ASCII (UTF-8 compatible) |

Nguồn: `reports/data_audit/file_inventory.csv`; bản trích xuất giữ nguyên scope của artifact. Đơn vị và phần trăm được ghi trong tiêu đề cột.


Wide format đặt mỗi tuần ở một cột. Chuyển sang long format dùng khóa `(Store, Product, date)`; không nối dọc các file Week 1–8 vì chúng là snapshot tích lũy, sẽ đếm lặp lịch sử. Toàn bộ 599 cặp được giữ, không sinh tích Descartes. Encoding byte hiện có là ASCII đọc được bằng UTF-8, không cần chuyển mã tùy tiện.

## 3.2. Data Dictionary và quan hệ bảng

**Bảng 3.2. Từ điển dữ liệu nghiệp vụ rút gọn**

| Bảng/biến | Kiểu chuẩn và ý nghĩa | Khóa/đơn vị và điểm cần tránh |
|---|---|---|
| Sales: Store, Product | Nullable integers, mã ẩn danh | Khóa cặp thực tế, không là mức đo liên tục |
| Sales: cột ngày/date, sales | Monday date và số nguyên không âm | Tuần và đơn vị bán quan sát; missing không đổi thành0 |
| In Stock: in_stock | Nullable boolean | True còn hàng cuối tuần, False hết cuối tuần, unknown giữ NA |
| Master | ProductGroup, Division, Department, DepartmentGroup, StoreFormat, Format | Phân cấp mã, không có tên giải mã/ngày hiệu lực |
| Initial State | Tồn cuối Week 0, pipeline và trường trạng thái nguồn | Snapshot khởi tạo chung, không phải lịch sử kho thật |
| Submission Template | Store, Product, một cột lượng đặt | Đúng thứ tự mẫu, nguyên không âm |
| historical_long | Store, Product, date, sales, in_stock và hierarchy | Một cặp–tuần; tách historical với official_test |

Nguồn: `docs/DATA_DICTIONARY.md`, `reports/data_audit/column_schema.csv` và source loader chính thức. Từ điển đầy đủ trong phụ lục, không suy ý nghĩa sản phẩm từ mã số. Một số trường giao dịch Initial State là placeholder0; không tự “sửa” bằng công thức của tuần mô phỏng đã vận hành.

File In Stock dù tên Week 0 chứa cả cờ test tới03/06/2024. Data layer phải cắt theo as-of-date trước khi tạo đặc trưng. Files Sales Week 1–8 chỉ kiểm tra schema/tính toàn vẹn trong Data Audit; không phân tích nhu cầu test để lựa chọn mô hình. Dữ liệu lịch sử, dữ liệu chính thức đã reveal, giá trị ước lượng và mô phỏng được gắn scope riêng.

## 3.3. Chất lượng dữ liệu

Data Audit xác nhận các snapshot có cùng khóa/thứ tự, phần chồng lấn nhất quán, không bản ghi trùng hoặc giá trị âm/nonfinite/noninteger trong miền số lượng. Historical long có 0 ô thiếu ở nguồn đã kiểm tra. Kết luận này chỉ áp dụng bộ hiện tại; loader vẫn hỗ trợ hoặc từ chối thiếu theo contract, không thay việc audit dữ liệu mới.

Có 40.614 quan sát sales=0, tương ứng 43,1866%; cờ False là 10.517 ô, tương ứng 11,1832%. Trong các tuần zero có 30.097 ô vẫn True. Do đó không thể đổi mọi zero thành stockout hoặc impute tất cả. False cũng không xác định lượng cầu bị mất; code giữ raw sales để đối chiếu phương pháp.

## 3.4. Thống kê mô tả, phân phối và thời gian

Tổng lượng bán historical là 276.648 đơn vị. Phân phối lệch, nhiều zero và một số đỉnh lớn khiến metric theo đơn vị gộp dễ bị ảnh hưởng bởi chuỗi quy mô cao. Điều này tạo cơ sở thử scaling và đánh giá theo nhóm, không phải lý do loại chuỗi khó.

**Hình 3.1. Phân phối doanh số quan sát lịch sử — đơn vị/SKU-tuần**

![Phân phối doanh số](figures/3_1_distribution.png)

Nguồn: `reports/eda/figures/01_distribution.png`, bảng `descriptive_statistics.csv`. Chú thích: biểu đồ gốc có nhãn phân phối/đơn vị. Nhận xét: phần lớn quan sát nhỏ trong khi đuôi phải dài; xem đồng thời MAE và RMSE, không kết luận mọi đỉnh là lỗi.

**Hình 3.2. Tổng lượng bán theo tuần và đường mô tả xu hướng — đơn vị/tuần**

![Tổng sales tuần](figures/3_2_weekly.png)

Nguồn: `reports/eda/figures/02_weekly_trend.png`, `weekly_sales.csv`, `trend_summary.csv`. Nhận xét: mức tổng thay đổi theo thời gian, nhưng xu hướng fit toàn kỳ chỉ dùng báo cáo. Mùa khác nhau và availability thay đổi có thể cùng tác động; không chuyển đường này thành feature cho origin trước đó.

EDA có bảng theo cửa hàng, sản phẩm và phân cấp; tổng lớn cần đọc cùng số cặp được quan sát. Hierarchy là snapshot tĩnh, nên không xác thực được phân loại lịch sử có thay đổi hay không. Mô tả seasonality và ACF cho thấy cần đối chứng seasonal naive; khoảng lịch sử chỉ có vài chu kỳ năm nên không chứng minh mùa vụ ổn định cho mọi SKU. Các bảng/hình gốc, công thức ACF và nhận xét chi tiết được giữ trong `docs/EDA_REPORT.md`, liên kết ở phụ lục.

## 3.5. Nhu cầu gián đoạn và phân nhóm

Với T tuần đầy đủ và \(N_+\) tuần sales dương, \(ADI=T/N_+\). Với ít nhất hai lượng dương, \(CV^2=(s_+/\bar y_+)^2\), trong đó \(s_+\) là độ lệch chuẩn mẫu với ddof=1, \(\bar y_+\) là trung bình các lượng dương. All-zero, thiếu hoặc quá ít lần dương có trạng thái không xác định, không ép vào Smooth. Ngưỡng xấp xỉ ADI1,32/CV²0,49 tham khảo [Syntetos và cộng sự (2005)](BIBLIOGRAPHY.md#sbc2005); dự án khai báo trường hợp bằng ngưỡng thuộc phía cao.

**Bảng 3.3. Phân nhóm mô tả toàn lịch sử**

| Nhóm | Số chuỗi | Sản lượng (đơn vị) | Tỷ lệ chuỗi (%) | Tỷ lệ sản lượng (%) |
| --- | --- | --- | --- | --- |
| Erratic | 36 | 68.001 | 6,0100 | 24,5803 |
| Intermittent | 318 | 63.902 | 53,0885 | 23,0987 |
| Lumpy | 193 | 43.587 | 32,2204 | 15,7554 |
| Smooth | 52 | 101.158 | 8,6811 | 36,5656 |

Nguồn: `reports/eda/tables/counts_demand_segment.csv`; bản trích xuất giữ nguyên scope của artifact. Đơn vị và phần trăm được ghi trong tiêu đề cột.


**Hình 3.3. Phân nhóm ADI–CV² trên toàn historical — trục không có đơn vị**

![Phân nhóm nhu cầu](figures/3_4_segments.png)

Nguồn: `reports/eda/figures/11_demand_segments.png`; từng điểm là một cặp, đường tham chiếu là ngưỡng phân nhóm. Nhận xét: các nhóm gián đoạn chiếm phần lớn số chuỗi nhưng không thay thế đánh giá forecast/policy. Nhãn mô tả toàn lịch sử chỉ dành cho chương này; nhãn cho modeling phải fit trong từng prefix train.

XYZ dùng CV của toàn sales kể cả zero, khác CV² lượng dương; ABC theo tổng **sản lượng**, không theo doanh thu vì không có giá. Quy ước XYZ0,5/1,0 và ABC80%/95% là lựa chọn phân tích công khai của đồ án, không ngưỡng tối ưu từ VN2. Ties và item vượt ranh giới được xử lý nhất quán theo segmentation code.

## 3.6. Stockout, outlier và ý nghĩa nghiệp vụ

**Hình 3.4. Bảng chéo zero sales và availability — số quan sát SKU-tuần**

![Zero so với stockout flags](figures/3_3_zero_flags.png)

Nguồn: `reports/eda/figures/08_zero_stockout_cross.png`, `zero_stockout_cross.csv`. Chú thích: cờ phản ánh tồn cuối tuần từ nguồn, không là tồn simulator. Nhận xét: zero khi True chứng minh không thể đồng nhất zero với stockout; nếu masking quá rộng sẽ bỏ nhiều thông tin hợp lệ.

Có 4.649 ô vượt upper Tukey fence theo chuỗi. Đồ án không xóa hoặc winsorize vì thiếu nhãn lỗi/khuyến mãi; các điểm này có thể là quan sát hợp lệ. Fence fit toàn historical chỉ là mô tả, không bộ lọc hợp lệ cho backtest. Missing ở dữ liệu hiện tại bằng 0 không có nghĩa code được phép giả định mọi dữ liệu tương lai đầy đủ; QA đã phát hiện điểm ADI v1 và lưu bản sửa v2 riêng.

## 3.7. Phát biểu bài toán nghiệp vụ và giới hạn

Người lập kế hoạch cần biết dữ liệu nào đã sẵn có, forecast nào được dùng, đơn sẽ tới khi nào và tác động cost–service trong cùng điều kiện. Hệ thống cần trả lời được vì sao đề xuất đặt một lượng, thay vì chỉ hiển thị con số. Không có phỏng vấn doanh nghiệp thực; requirements được suy từ rule VN2 và các use case nghiên cứu đã triển khai.

RQ1 được trả lời trong phạm vi bộ dữ liệu: doanh số có nhiều zero, khác biệt quy mô và dấu hiệu giới hạn quan sát; dữ liệu sạch theo các kiểm tra miền/khóa nhưng không đồng nghĩa quan sát được true demand. Kết luận này dẫn tới đối chứng raw/mask/scaling và quy trình an toàn thời gian ở Chương 4.


---

# Chương 4. Phương pháp và mô hình

## 4.1. Khung nghiên cứu và phân biệt vai trò phương pháp

Khung nghiên cứu nối bốn bước: dữ liệu được kiểm định → dự báo theo thông tin sẵn có → quyết định có xét pipeline → mô phỏng và đánh giá. Mỗi bước giữ metadata/cutoff để phép so sánh không bị thay đổi bởi số cặp hoặc lịch tuần. Thiết kế tham khảo predict-then-optimize, nhưng các lựa chọn được xác minh bằng source/artifacts của đồ án, không suy rằng đã tái lập toàn bộ giải pháp đội thắng.

**Bảng 4.1. Trạng thái phương pháp trong đồ án**

| Thành phần | Trạng thái và vai trò |
|---|---|
| Official benchmark/simulator | Source tham chiếu giữ nguyên, benchmark tái lập và simulator riêng kiểm parity |
| Baseline, global ML, quantile | Đã hiện thực, huấn luyện và đánh giá bằng artifacts thực |
| Raw/mask, có/không scaling | Đã so trong thí nghiệm ML và ablation |
| Weighting/historical imputation | Pipeline có implementation/tests; chưa có so sánh ML/official hoàn chỉnh như raw/mask |
| Safety/projected/quantile/WOS/order-up-to | Đã finite-grid validation; không global optimum |
| Monte Carlo cost-aware | Chưa triển khai/kiểm thử; không có kết quả để báo cáo |

Nguồn: `src/`, `configs/`, model cards và manifest; đây là trạng thái hiện thực, không gán tất cả lựa chọn trong framework thành đóng góp thuật toán mới.

## 4.2. Tiền xử lý và stockout handling

Pipeline giữ `raw_sales`, chuẩn hóa ngày Monday, khóa và nullable flag. Các trạng thái missing observation, observed zero và suspected censored được phân biệt. Raw method không thay sales. Mask đưa effective value/nhãn nghi bị giới hạn ra khỏi loss hợp lệ, nhưng không xóa SKU khỏi đánh giá. Weighting gán trọng số nhỏ hơn cho suspected observations; missing target có trọng số0. Unknown flag không tự suy từ zero hoặc tồn simulator.

Historical imputation dùng donor trước origin/tuần cần ước lượng và đã xác nhận in-stock. Với cửa sổ w, proxy cho tuần suspected là giá trị lớn hơn giữa sales quan sát và trung bình donor hợp lệ của w tuần trước. Không có donor thì không bịa giá trị. Missing gốc không được tự điền; proxy không được gọi là nhu cầu thật đã phục hồi. Trong các kết quả chính, chỉ raw/mask được train đối chứng; không trình bày imputation là phương pháp đã cải thiện metric.

## 4.3. Đặc trưng, scaling và target

Đặc trưng lấy từ prefix đến t. Quy ước `lag_1` là tuần mới nhất đã biết **t**, không phải t−1; do đó H1 có target t+1 và không bị dùng làm feature. `lag_j=y_{t-j+1}`. Rolling windows kết thúc tại t, calendar lấy từ tuần đích vốn biết trước. Metadata origin/target/nhãn/weight không đưa vào InputSchema của model.

**Bảng 4.2. Nhóm đặc trưng đã dùng**

| Nhóm | Thành phần | Cơ chế an toàn |
|---|---|---|
| Lag | 1,2,3,4,8,13,26,52 | Chỉ effective sales≤t |
| Rolling | Mean/median/std/min/max cửa sổ4,13,26 | Right-aligned; không center qua tương lai |
| Trend/intermittency | Mean4−mean13, zero ratio, weeks-since-positive, ADI | Prefix theo chuỗi; raw zero khác missing |
| Availability | Stockout ratio, flag missing, sales missing, imputed ratio | Chỉ flags đã biết; unknown giữ ý nghĩa |
| Calendar | Tuần ISO, năm, sin/cos mùa vụ tuần đích | Lịch biết trước, không realized sales |
| Hierarchy | Store/Product và mã Master | Categorical vocabulary fit trên train; Master static là giả định |
| Scale/history | Trailing scale, số tuần đã có | Không fit toàn lịch sử cho origin cũ |

Nguồn: `src/features.py`, `src/forecasting.py`, `configs/features.yaml`, `docs/FEATURE_DICTIONARY.md`. Hierarchy hiện dùng mã danh mục tĩnh; không tuyên bố đã có mô hình reconciliation phân cấp hoặc group-sales lags ngoài code.

Với effective series \(x\), scale \(s_{i, t}\) là mean53 tuần gần nhất có giá trị, chặn dưới1; nếu không có giá trị hợp lệ thì1 là đơn vị scale bảo vệ chứ không điền sales. Khi bật scaling:

\[
y^{scaled}_{i, t+h}=x_{i, t+h}/s_{i, t},\qquad
\widehat y_{i, t+h|t}=\max(0, s_{i, t}f_h(X_{i, t})). \tag{4.1}
\]

Scale tính ở origin, không từ target tương lai. Target scaled/proxy chỉ dành cho loss; metric dùng raw observed target. Các giá trị trailing với NaN tuân theo phương pháp xử lý đã khóa. QA phát hiện fast ADI v1 không giữ unknown sau missing raw; v2 sửa riêng, chưa thay frozen models. Trên historical đầy đủ v1/v2 có kiểm tra equivalence.

## 4.4. Baseline và mô hình học máy

Baseline gồm naive, MA4/13/26, seasonal naive52, Croston, SBA và level smoothing `ets_ann`. Croston/SBA dùng alpha 0,1; khởi tạo size bằng lượng dương đầu, interval bằng vị trí lần dương đầu cộng1, giữ cả các zero đầu chuỗi. Nếu cả history bằng 0, trả forecast0. Seasonal naive thiếu chu kỳ hoặc baseline nhận missing không hợp lệ thì báo lỗi, không tạo giá trị thay thế.

LightGBM và CatBoost là global models với estimator riêng H1, H2, H3. Raw/mask×scaling tạo các biến thể kiểm soát. Categorical được truyền native, schema học trên train; category chưa biết được map unknown/missing theo family. Numeric missing được xử lý theo native implementation. Point loss là squared-error/RMSE; quantile LightGBM riêng ở q 0,1/0,5/0,9 dùng raw/no-scale.

Hyperparameters chọn trong initial training bằng Optuna TPE, hai trials mỗi family, seed2026, hai CPU threads, tối đa80 cây. Đây là ngân sách pilot, không convergence proof. Optuna sampler tham khảo [tài liệu chính thức](BIBLIOGRAPHY.md#optunadocs). Tham số selected thực tế:

```json
{
  "lightgbm": {
    "num_leaves": 15,
    "learning_rate": 0.09983034563220446
  },
  "catboost": {
    "depth": 5,
    "learning_rate": 0.09983034563220446
  }
}
```

Nguồn: `results/forecasting/selected_params.json`. Trong mỗi cutoff, tám target-weeks cuối của train dành chọn số vòng early stopping, rồi refit toàn train hợp lệ. Code frozen hardcode một số knobs; guard Phase 11 chỉ cho canonical config. Không sửa YAML rồi cho rằng đã dùng seed/trees/origins khác.

## 4.5. Validation design và kiểm soát leakage

Historical initial117 tuần kết thúc03/07/2023;40 tuần đích validation10/07/2023–08/04/2024. Origins chung03/07/2023–18/03/2024 có đủ H1–H3 nằm trong history, nên có 38 origins chứ không40 origins đầy đủ. Mọi model giữ599 cặp và cùng origin/target. Baselines cập nhật mỗi origin; ML refit block 12 tuần, training origins thưa4 tuần từ index52 để giới hạn compute. Cadence khác nhau là yếu tố cần thừa nhận khi so runtime/accuracy.

HPO dùng origin indices100/108 nằm trong117 tuần đầu. Nhãn hợp lệ thỏa `target_week≤fit_cutoff≤forecast_origin`. Donor/imputer/scaler/vocabulary và nhãn demand pattern đều chỉ dùng prefix. Training frame có thể lưu target tương lai để thuận tiện join, nhưng bộ lọc target-cutoff quyết định tập fit; InputSchema loại toàn bộ target metadata. Future perturbation tests thay sales/flags sau cutoff để kiểm tra preprocessing, scale và prediction inputs trước cutoff không đổi.

Policy tuning dùng20 tuần đầu của40 tuần cuối, evaluation dùng20 tuần sau, với common simulated initial state và warm-up theo protocol. Đoạn này đã có tiếp xúc qua EDA/ML nên không gọi untouched final holdout. Official Test không dùng cho chọn tham số, và limitations prior exposure được trình bày ở Chương 6.

## 4.6. Simulator và mô hình toán

Gọi k là tuần quyết định/mô phỏng, i là cặp. \(I_{i, k-1}\) là tồn cuối tuần trước, \(Q_{i, k}\in\mathbb Z_{\ge0}\) là đơn đầu tuần k, \(A_{i, k}\) là receipts đến hạn. Với lead time L, đơn mới đến đầu k+L; receipts còn gồm pipeline khởi tạo. \(D_{i, k}\) là sales CSV được dùng làm demand simulator. Trình tự:

\[
B_{i, k}=I_{i, k-1}+A_{i, k},\quad
V_{i, k}=\min(B_{i, k}, D_{i, k}),\quad
U_{i, k}=D_{i, k}-V_{i, k},\quad
I_{i, k}=B_{i, k}-V_{i, k}. \tag{4.2}
\]

B là available stock, V lượng phục vụ, U lost units, I ending stock, đều đơn vị hàng. U không chuyển thành nợ tuần sau. Pipeline lưu absolute arrival week, nhận đúng một lần; không tính phí giữ transit. Lead time0 nhận đơn mới trước sales cùng tuần; canonical VN2 là L2, R1.

Mục tiêu score chính thức:

\[
J(\theta)=\sum_{k=3}^{8}\sum_i [h_c I_{i, k}(\theta)+pU_{i, k}(\theta)],\quad h_c=0{,}2,\ p=1. \tag{4.3}
\]

\(\theta\) là tham số policy từ tập candidate; h_c có đơn vị EUR/đơn vị cuối tuần, p là EUR/đơn vị mất bán. Đơn được đặt tuần 1–6, tuần 7–8 bằng 0; quantities/inventory không âm, nguyên, deliveries đầy đủ. \(Q_{i, k}\) chỉ phụ thuộc thông tin đến k−1 và trạng thái đã biết, không phải nghiệm perfect-foresight dùng demand tương lai. Week 1–2 setup báo riêng. Historical tuning thay miền k bằng đoạn lịch sử quy định và dùng common simulated initial state, không dùng official initial làm lịch sử doanh nghiệp.

## 4.7. Chính sách và tối ưu hữu hạn

Inventory position \(IP=I_{k-1}+\sum_{a\ge k}Pipeline_a\) trước đơn mới. Với vector forecasts \((f_1, f_2, f_3)\), order-up-to target ở coverage c≤3 là \(S=\sum_{j=1}^{3}\min(1,\max(c-j+1,0))f_j\). Fixed WOS dùng \(cf_1\). Safety thêm \(b\sum_j(q_{0.9, j}-q_{0.1, j})/2\); half-width này không phải độ lệch chuẩn Gaussian đã ước lượng.

Projected policy mô phỏng H1/H2 bằng max(stock−forecast,0), thêm receipts đúng tuần, rồi thêm pipeline cũ đến H3. Kết quả \(P\) là tồn trước đơn **mới** ở tuần nhận, đã gồm receipts cũ H3. Không để stock âm rồi dùng nó làm backlog. Target projected là \(cf_3+b(q_{0.9,3}-q_{0.1,3})/2\); quantile policy là \(q_{q,3}\). Đơn riêng:

\[
Q=\lceil\max(S-base,0)\rceil,\quad base=IP\text{ hoặc }P\text{ tùy policy}. \tag{4.4}
\]

Official benchmark giữ rounding/rule nguồn riêng. Tuning22 candidates theo minimum historical cost trong mỗi family, ties theo thứ tự, không tối ưu lại từng SKU trên evaluation. Selected coverage 3 cho order-up-to, safety factor 0, projected coverage 1,5/b0 và quantile0,9; safety 0 trùng order-up-to là kết quả thật. Quantile hybrid Official dùng masked point projection và raw quantile, không một model quantile mới stockout-aware.

Simulator riêng so từng SKU/tuần với official cùng đơn, tolerance cost1e−9, quantity exact. Chương 5 mô tả kiến trúc giúp lưu và sử dụng các đối tượng này; Chương 6 kiểm chứng hiệu quả và giới hạn suy luận.


---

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

**Hình 5.1. Kiến trúc hiện tại từ UI tới dữ liệu và pipeline nghiên cứu**

```mermaid
flowchart LR
  U["Người dùng local / hội đồng"] --> UI["Streamlit: 12 trang, Plotly, filters đồng bộ"]
  UI --> DS["Dashboard services: cache / read-only / as-of"]
  DS --> DB[("SQLite: observations + generated facts + provenance")]
  DS --> FA[("Frozen model và result artifacts")]
  DS --> WI["What-if historical MA26 / warm-up riêng"]
  WI --> ENG["Policies + Inventory Engine"]
  OP["Operator CLI"] --> AUD["Data Audit / causal features / training / validation"]
  RAW[("Reference bất biến")] --> AUD
  AUD --> FA
  FA --> IMP["Validated import + reconciliation"] --> DB
  OP --> QA["QA: manifest / leakage / parity / tests"]
  QA --> RAW & FA & DB
  DS --> EX["Báo cáo / CSV VN2 mô phỏng"]
```

Nguồn: tổng hợp theo `dashboard/app.py`, `dashboard/services/`, `src/` và validated import Phase11; source sơ đồ: `reports/thesis/diagrams/current_system.mmd`.


Sơ đồ5.1 mô tả hệ thống hiện tại: UI truy cập SQLite/repositories và model/result artifacts qua `dashboard/services/`, rồi trình bày bằng components/pages. App không huấn luyện lại khi thay filter. Cache data có revision/TTL, mỗi query mở connection read-only, inference resource có lock. Pipeline train vẫn đọc files, SQLite là projection hậu nghiệm chứ không âm thầm thay nguồn train.

**Hình 5.2. Kiến trúc hệ thống**

```mermaid
flowchart TD
  CLI["CLI scripts / Python calls — existing entrypoints"]
  RAW[("Immutable reference CSV / official source")]
  LOAD["Data loader / audit — schema and split gate"]
  FEAT["Preprocessing / features / targets — causal as-of"]
  FC["Baselines / LightGBM / CatBoost / quantile registry"]
  POL["Policies / inventory state and pipeline"]
  SIM["Inventory engine / official adapter / submission"]
  EV["Backtesting / metrics / experiment tracking"]
  ART[("Historical / models / OOF / orders / results / manifest files")]
  IMP["Phase9 importer — verify / transaction / reconcile"]
  DB[("SQLite STRICT / FK / WAL / indexed facts")]
  REPO["ObservationRepository / ExperimentRepository"]
  REP["CLI / SQL / Vietnamese docs and reports"]
  CLI --> LOAD & FC & EV & IMP
  RAW --> LOAD --> FEAT --> FC --> POL --> SIM --> EV
  FC & LOAD & EV --> ART
  ART & RAW --> IMP --> DB --> REPO --> REP
  ART --> REP
```

Nguồn: `docs/diagrams/architecture.mmd`. Sơ đồ có thể chỉnh sửa; lớp giao diện Streamlit Phase10 được giải thích bổ sung trong nội dung chương.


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

**Hình 5.3. Use case của lớp CLI/repository đã triển khai ở Phase9**

```mermaid
flowchart LR
  A["Analyst / Planner"]
  O["Operator"]
  R["Reviewer"]
  subgraph SYS["VN2 DSS — CLI, Python và SQLite local"]
    U1(["UC01 Audit / load dữ liệu"])
    U2(["UC02 Init / import SQLite"])
    U3(["UC03 Query history as-of"])
    U4(["UC04 Forecast / OOF"])
    U5(["UC05 Policy / simulation / export"])
    U6(["UC06 Compare / trace experiments"])
    U7(["UC07 Query orders / position"])
    V(["Verify manifest / hashes / integrity"])
  end
  A --> U1 & U3 & U4 & U5 & U6 & U7
  O --> U1 & U2 & U5
  R --> U6 & U7
  U2 -. "include" .-> V
  U5 -. "include: freeze và parity" .-> V
  U4 -. "cùng quy tắc past-only" .-> U3
  U5 -. "include" .-> U4
  U7 -. "truy nguồn" .-> U6
```

Nguồn: `docs/diagrams/use_cases.mmd`. Sơ đồ có thể chỉnh sửa; lớp giao diện Streamlit Phase10 được giải thích bổ sung trong nội dung chương.


Các use case lõi được truy cập qua CLI/Python và các màn hình tương ứng. Người vận hành audit/import; analyst tra cứu/dự báo/mô phỏng; reviewer so sánh và truy nguồn. UI không cung cấp mọi thao tác train hay import như một nút nghiệp vụ. Chi tiết precondition/postcondition/exception ở `docs/USE_CASE_SPECIFICATION.md`.

**Bảng 5.3. Đặc tả rút gọn use case đề xuất đặt hàng**

| Thành phần | Nội dung đã triển khai |
|---|---|
| Tiền điều kiện | Có run/artifact đúng checksum, origin và cặp hợp lệ, state/pipeline sẵn |
| Luồng chính | Chọn run/cặp/origin → tải inputs as-of → forecast/trace → so target−base → hiển thị/explain → export |
| Hậu điều kiện | Xem được receipts/target/orders; CSV đầy đủ template, không gửi đơn thật |
| Luồng lỗi | Thiếu model/DB/results hoặc scope rỗng: thông báo có hướng xử lý, không fake fallback |

Nguồn: `dashboard/services/decisions.py`, `src/order_explanation.py`, tests dashboard/submission. Export toàn bộ template không bị cắt theo SKU đang xem, tránh submission thiếu cặp.

**Hình 5.4. Activity nhập dữ liệu**

```mermaid
flowchart TD
  S(["Bắt đầu CLI import"])
  V["Verify manifest, raw/model hashes và journal hoàn chỉnh"]
  G{"Schema/version và fingerprint hợp lệ?"}
  E(["Báo lỗi; không sửa nguồn"])
  I{"Đã có đúng fingerprint?"}
  C["Kiểm tra counts/integrity; không insert"]
  B["BEGIN IMMEDIATE"]
  L["Import artifacts, dimensions, observations, contexts và result facts"]
  Q["Đối soát raw/generated values, metrics, FK và hashes sau import"]
  P{"Tất cả đạt?"}
  R["ROLLBACK toàn batch"]
  W["COMMIT; ghi report JSON"]
  F(["Kết thúc"])
  S --> V --> G
  G -- "Không" --> E
  G -- "Có" --> I
  I -- "Có" --> C --> F
  I -- "Chưa" --> B --> L --> Q --> P
  P -- "Lỗi" --> R --> E
  L -. "exception" .-> R
  P -- "Đạt" --> W --> F
```

Nguồn: `docs/diagrams/activity_import.mmd`. Sơ đồ có thể chỉnh sửa; lớp giao diện Streamlit Phase10 được giải thích bổ sung trong nội dung chương.


Nhận xét: dữ liệu chỉ được commit sau validation và reconciliation; lỗi giữa transaction phải rollback, không để batch nửa chừng.

**Hình 5.5. Activity ra quyết định**

```mermaid
flowchart TD
  S(["Runner đã có model/policy/manifest khóa"])
  K["Chọn Week k; history chỉ tới k-1"]
  T{"k <= 6?"}
  F["Dự báo direct H1-H3 bằng weights cố định"]
  P["Tính position/projection với pipeline và lost sales"]
  O["Order = ceil max target - base, 0"]
  X["Export đúng template và journal hash cho mọi experiment"]
  Z["Order = 0; ghi decisions event"]
  D["Sau commit mới reveal demand/flags tuần k"]
  R["Nhận hàng đến hạn; bán; lost sales; tồn cuối; lên lịch hàng mới"]
  N{"k < 8?"}
  C["Score Week 3-8; setup riêng; official parity; reports"]
  E(["Kết thúc — giữ artifacts bất biến"])
  S --> K --> T
  T -- "Có" --> F --> P --> O --> X --> D
  T -- "Không" --> Z --> D
  D --> R --> N
  N -- "Có: k=k+1" --> K
  N -- "Không" --> C --> E
```

Nguồn: `docs/diagrams/activity_decision.mmd`. Sơ đồ có thể chỉnh sửa; lớp giao diện Streamlit Phase10 được giải thích bổ sung trong nội dung chương.


Nhận xét: lựa chọn policy không nhận realized demand tương lai. Simulator mới đọc demand sau khi quyết định được ghi ở runner chính thức.

**Hình 5.6. Sequence nhập snapshot**

```mermaid
sequenceDiagram
  actor O as Operator
  participant CLI as import_results.py
  participant V as Frozen artifact validators
  participant I as repositories.importer
  participant DB as SQLite
  O->>CLI: --db / --run-dir / --include-validation
  CLI->>I: import_project(options)
  I->>V: Verify manifest, journal, input values, hashes
  V-->>I: Frozen inputs và completed run
  I->>DB: initialize; check version/schema hash
  I->>DB: Query fingerprint
  alt Cùng snapshot đã import
    DB-->>I: Stored summary
    I->>DB: Counts / integrity check
    I-->>CLI: idempotent_reuse = true
  else DB mới
    I->>DB: BEGIN IMMEDIATE
    I->>DB: Parameter-bound bulk inserts
    I->>DB: Reconciliation queries / FK / integrity
    I->>V: Recheck all input SHA-256
    alt Passed
      I->>DB: Save summary; COMMIT
      I-->>CLI: Actual audit counts / differences
    else Error
      I->>DB: ROLLBACK
      I-->>CLI: Exception, no partial batch
    end
  end
  CLI-->>O: JSON report or explicit failure
```

Nguồn: `docs/diagrams/sequence_import.mmd`. Sơ đồ có thể chỉnh sửa; lớp giao diện Streamlit Phase10 được giải thích bổ sung trong nội dung chương.


Nhận xét: boundary Phase 11 bổ sung `validated_import` trước legacy importer trong sequence này; v1 giữ nguyên bytes để bảo toàn provenance. Reuse DB cần so values, không chỉ row counts.

**Hình 5.7. Sequence dự báo–đặt hàng**

```mermaid
sequenceDiagram
  actor A as Analyst
  participant R as Official runner
  participant F as FrozenForecaster / FeaturePipeline
  participant P as Policy / state copy
  participant J as Submission / hash journal
  participant D as Raw week reader
  participant S as InventoryEngine
  A->>R: Frozen config / initial state / model artifacts
  loop Weeks 1-8
    alt Weeks 1-6
      R->>F: History through k-1; flags cutoff
      F-->>R: H1-H3 / quantiles
      R->>P: Forecast, on-hand, pipeline
      P-->>R: Integer nonnegative order
      R->>J: Write 16 orders and decisions_committed
    else Weeks 7-8
      R->>J: decisions_committed with no new orders
    end
    R->>D: Read current demand and stock flags only now
    D-->>R: Revealed observation
    R->>S: Prior state, revealed demand, committed order
    S-->>R: Receipts / served / lost / end / pipeline / costs
    R->>J: week_revealed_and_simulated
  end
  R-->>A: Score Week3-8, setup, parity, artifacts
  Note over R,S: Existing Phase8 flow; Phase9 import does not replay this.
```

Nguồn: `docs/diagrams/sequence_decision.mmd`. Sơ đồ có thể chỉnh sửa; lớp giao diện Streamlit Phase10 được giải thích bổ sung trong nội dung chương.


Nhận xét: forecast là đầu vào quyết định; actual dùng hậu kiểm/mô phỏng, không đi ngược vào feature của quyết định đã ghi.

## 5.4. Data flow và cơ sở dữ liệu

**Hình 5.8. DFD mức ngữ cảnh**

```mermaid
flowchart LR
  E1["E1 Analyst / Operator"]
  E2["E2 Reviewer"]
  E3["E3 VN2 reference và official source local"]
  P0(("P0 Inventory Decision Support"))
  E1 -- "Config / cutoff / CLI commands" --> P0
  E3 -- "CSV / hierarchy / initial / simulator rules" --> P0
  P0 -- "Audit, forecast, simulated orders, cost/service reports" --> E1
  P0 -- "Manifest, evidence và read-only result queries" --> E2
  E2 -- "Run / SKU / horizon selection" --> P0
```

Nguồn: `docs/diagrams/dfd_context.mmd`. Sơ đồ có thể chỉnh sửa; lớp giao diện Streamlit Phase10 được giải thích bổ sung trong nội dung chương.


**Hình 5.9. DFD mức1**

```mermaid
flowchart LR
  E1["E1 Analyst / Operator"]
  E2["E2 Reviewer"]
  D0[("D0 Reference raw / official code")]
  P1(("P1 Validate / normalize"))
  D1[("D1 Historical long / audit")]
  P2(("P2 Causal features / train / forecast"))
  D2[("D2 Models / OOF / frozen config")]
  P3(("P3 Policy / simulation / evaluation"))
  D3[("D3 Completed results / orders / manifests")]
  P4(("P4 Verify / import / reconcile"))
  D4[("D4 SQLite observations / registry / facts / lineage")]
  P5(("P5 Parameterized queries / reports"))
  E1 -- "Cutoffs, config, CLI" --> P1 & P2 & P3 & P4
  D0 -- "Observed data and schema" --> P1
  P1 --> D1 --> P2
  P2 --> D2 --> P3
  D0 -- "Initial state / sequential reveal / rules" --> P3
  P3 --> D3 --> P4
  D0 & D1 & D2 -- "Verified inputs / metadata" --> P4
  P4 --> D4 --> P5
  D3 -- "Plots / reports / source trace" --> P5
  E2 -- "Run / SKU / date query" --> P5
  P5 -- "Metrics / lineage / cost-service trade-off" --> E1 & E2
```

Nguồn: `docs/diagrams/dfd_level1.mmd`. Sơ đồ có thể chỉnh sửa; lớp giao diện Streamlit Phase10 được giải thích bổ sung trong nội dung chương.


Nhận xét cho hai DFD: nguồn raw, artifacts generated và reports là các kho dữ liệu khác vai trò. DB không biến simulated inventory thành quan sát tồn kho doanh nghiệp.

**Hình 5.10. ERD database**

```mermaid
erDiagram
  ImportBatches ||--o{ Artifacts : fingerprints
  ImportBatches ||--o{ SimulationRuns : imports
  Artifacts ||--o{ Stores : source
  Artifacts ||--o{ Products : source
  Stores ||--o{ StoreProducts : carries
  Products ||--o{ StoreProducts : stocked_at
  StoreProducts ||--o{ WeeklySales : observed
  StoreProducts ||--o{ StockAvailability : flagged
  StoreProducts ||--o{ RawInitialStates : source_snapshot
  Weeks ||--o{ WeeklySales : dates
  Weeks ||--o{ StockAvailability : dates
  Models ||--o{ ModelArtifacts : version_files
  Artifacts ||--o{ ModelArtifacts : checksum
  Models ||--o{ SimulationRuns : primary_model
  InventoryPolicies ||--o{ SimulationRuns : selected_policy
  SimulationRuns ||--o{ RunModels : permits_context
  Models ||--o{ RunModels : primary_or_auxiliary
  SimulationRuns ||--o{ RunArtifacts : provenance
  Artifacts ||--o{ RunArtifacts : linked
  RunModels ||--o{ Forecasts : contextualizes
  RunModels ||--o{ InventoryStates : contextualizes
  RunModels ||--o{ PurchaseOrders : contextualizes
  RunModels ||--o{ SimulationResults : contextualizes
  RunModels ||--o{ ExperimentMetrics : contextualizes
  StoreProducts ||--o{ Forecasts : predicted
  StoreProducts ||--o{ InventoryStates : simulated
  StoreProducts ||--o{ PurchaseOrders : simulated_order
  InventoryStates ||--o{ InventoryPipeline : future_arrivals
  InventoryStates ||--o| SimulationResults : weekly_outcome
  Artifacts ||--o{ Forecasts : source
  Artifacts ||--o{ ExperimentMetrics : source
  SimulationRuns {
    TEXT run_id PK
    TEXT source_run_id
    TEXT experiment_id
    TEXT primary_model_id FK
    TEXT policy_id FK
    TEXT scope
    TEXT score_start FK
    TEXT score_end FK
  }
  Forecasts {
    TEXT run_id PK,FK
    TEXT model_id PK,FK
    TEXT policy_id PK,FK
    INTEGER store_id PK,FK
    INTEGER product_id PK,FK
    TEXT forecast_origin PK,FK
    INTEGER horizon PK
    REAL quantile PK
    TEXT target_week FK
    REAL prediction
    TEXT fit_cutoff FK
  }
  InventoryPipeline {
    TEXT run_id PK,FK
    INTEGER store_id PK,FK
    INTEGER product_id PK,FK
    TEXT as_of_week PK,FK
    TEXT arrival_week PK,FK
    INTEGER quantity
  }
```

Nguồn: `docs/diagrams/erd.mmd`. Sơ đồ có thể chỉnh sửa; lớp giao diện Streamlit Phase10 được giải thích bổ sung trong nội dung chương.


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

DB hiện có 35 runs, 1.502.292 forecast rows và 818 metrics. Cùng số hàng chưa chứng minh đúng; QA so raw keys/values, official outputs, OOF và metric provenance. Không dùng import timestamp giả làm thời điểm forecast của OOF vốn không ghi timestamp đó.

## 5.5. UI/UX và hướng dẫn sử dụng

Giao diện tiếng Việt dùng navy/trắng/xám, xanh lá cho trạng thái tích cực và Plotly tương tác. Sidebar đồng bộ run/cửa hàng/sản phẩm/khoảng ngày; product phụ thuộc store để không chọn cặp không có thật. Filter theo tuần nghiệp vụ, không theo ngày máy chạy2026. Có loading, empty state và error state.

Các trang hiện có: Tổng quan; Khám phá; Chất lượng; Phân tích nhu cầu; Dự báo; Quản lý tồn kho; Đề xuất đặt hàng; Mô phỏng chính sách; So mô hình; What-if; Giải thích; Xuất báo cáo/giới thiệu. Tổng quan tính cost theo giao của bộ lọc với score window; không cộng setup vào primary score. Dự báo cho chọn origin và hiển thị actual sau origin như hậu kiểm, không như thông tin có trước khi đặt.

Trang orders thể hiện on-hand, transit, forecast H1–H3, projected stock, target, quantity và lý do. What-if cho đổi cost/L/safety/coverage/q/policy nhưng dùng historical MA26 và warm-up riêng; sidebar model không biến nó thành backtest final ML. Importance/SHAP hiện từ rolling OOF H1 với cutoff/sample ghi rõ; không phải local SHAP mọi SKU hoặc final weights.

Để chạy: `.venv/Scripts/python.exe -m streamlit run dashboard/app.py --server.address=127.0.0.1`. Chuẩn bị assets theo README; mở localhost, chọn scope, xem KPI trước khi thu hẹp cặp, rồi thử What-if và export. [Hướng dẫn chi tiết](../../docs/USER_MANUAL.md) và [kịch bản demo](../../docs/DEMO_SCRIPT.md) là phụ lục vận hành. Khi thiếu artifacts, app báo lỗi thay vì tạo random data. Các kiểm tra chức năng và giới hạn được lượng hóa ở Chương 6.


---

# Chương 6. Thực nghiệm và đánh giá

## 6.1. Thiết lập, nguồn kết quả và thước đo

Chương này chỉ dùng artifacts đã chạy. Historical validation, policy evaluation và Official Test là ba phạm vi khác nhau; không so trực tiếp tổng cost của40 tuần,20 tuần và 6 tuần để xếp hạng. Các số được dựng lại từ CSV/JSON/XML bởi `scripts/build_thesis_evidence.py`; `evidence_ledger.json`, `table_manifest.json` và `artifact_hashes.json` ghi nguồn/chọn dòng/format/hash. Phase 12 biên soạn và kiểm chứng tài liệu, **không chạy mô hình hay Official Test mới**.

Môi trường thực nghiệm được ghi trong manifest/locks: Windows, Python3.11.9, seed2026, LightGBM/CatBoost/Optuna với versions đã pin. Tham số mô hình từ inner rolling initial117 tuần, policy từ historical tuning; final weights fit157 tuần rồi giữ cố định trongtest. Final run `20261127T195727_7863611b` có manifest SHA-256 `4cc0ccb72f540795f6dd13794a21f0126c00a9ee7b53b264c7cc312fe2c03f9b`.

Với N cặp dự báo–actual hợp lệ và \(e_j=\widehat y_j-y_j\):

\[
MAE=N^{-1}\sum|e_j|,\quad RMSE=\sqrt{N^{-1}\sum e_j^2},\quad
WAPE=\frac{\sum|e_j|}{\sum|y_j|},\quad Bias=N^{-1}\sum e_j. \tag{6.1}
\]

MAE/RMSE/Bias có đơn vị hàng; WAPE là tỷ lệ, chỉ xác định khi mẫu số dương. Bias dương là overforecast. MASE dùng lỗi naive lag1 của train-prefix riêng chuỗi làm scale; chỉ lấy hàng có scale>0 và báo valid count. Không gọi MASE>1 là bằng chứng thua naive forecast thực tế trên validation, vì mẫu số là lỗi naive **train**. Các chỉ số accuracy có thể tham khảo [Hyndman và Athanasopoulos (2021)](BIBLIOGRAPHY.md#hyndman2021); quy ước denominator/Bias cụ thể do code/protocol đồ án xác định.

Fill rate = tổng lượng phục vụ/tổng demand simulator khi demand>0. Average inventory là mean ending units/SKU-tuần. `stockout_rate` frozen là tỷ lệ SKU-tuần MissedSales>0, không cờ In Stock=False và không đơn thuần endingzero. Forecast pooled chứa các target lặp theo origin/horizon; không dùng số dòng đó như các quan sát độc lập hoặc cộng actual_sum thành tổng nhu cầu duy nhất.

## 6.2. Forecasting results trên lịch sử

**Bảng 6.1. Sai số historical rolling validation, gộp H1–H3**

| Mô hình | MAE (đơn vị) | RMSE (đơn vị) | WAPE (%) | Bias (đơn vị) | MASE |
| --- | --- | --- | --- | --- | --- |
| catboost_mask_scale0 | 2,1309 | 7,5411 | 64,3676 | -0,0291 | 1,1718 |
| catboost_mask_scale1 | 2,0189 | 7,0499 | 60,9854 | 0,0256 | 1,0519 |
| catboost_raw_scale0 | 2,1410 | 7,5678 | 64,6737 | -0,0336 | 1,1603 |
| catboost_raw_scale1 | 2,0270 | 7,1000 | 61,2293 | 0,0588 | 1,0487 |
| croston | 2,0694 | 7,3984 | 62,5101 | 0,0022 | 1,0596 |
| ets_ann | 2,0593 | 7,3904 | 62,2061 | 0,0355 | 1,0564 |
| lightgbm_mask_scale0 | 2,1208 | 7,6645 | 64,0634 | -0,0134 | 1,1273 |
| lightgbm_mask_scale1 | 2,0692 | 7,2778 | 62,5030 | 0,0969 | 1,0639 |
| lightgbm_raw_scale0 | 2,0969 | 7,6590 | 63,3408 | -0,0709 | 1,0965 |
| lightgbm_raw_scale1 | 2,0590 | 7,1366 | 62,1947 | 0,1539 | 1,0639 |
| ma_13 | 2,1394 | 7,6627 | 64,6248 | 0,1064 | 1,0866 |
| ma_26 | 2,0741 | 7,5532 | 62,6514 | -0,0268 | 1,0579 |
| ma_4 | 2,1978 | 7,9856 | 66,3888 | 0,0414 | 1,1227 |
| naive | 2,4398 | 8,7262 | 73,6982 | 0,0237 | 1,2663 |
| sba | 2,0355 | 7,4063 | 61,4850 | -0,1634 | 1,0487 |
| seasonal_naive | 2,3993 | 6,7989 | 72,4742 | -0,1089 | 1,2697 |

Nguồn: `results/forecasting/metrics_overall.csv`; bản trích xuất giữ nguyên scope của artifact. Đơn vị và phần trăm được ghi trong tiêu đề cột.


**Bảng 6.2. Sai số theo chân trời trên lịch sử**

| Mô hình | H | MAE | RMSE | WAPE (%) | Bias |
| --- | --- | --- | --- | --- | --- |
| catboost_mask_scale1 | 1 | 1,9563 | 7,3525 | 58,8954 | -0,3311 |
| catboost_mask_scale1 | 2 | 2,0054 | 7,3299 | 60,6070 | -0,0869 |
| catboost_mask_scale1 | 3 | 2,0951 | 6,4277 | 63,4675 | 0,4947 |
| lightgbm_mask_scale1 | 1 | 2,0046 | 7,5466 | 60,3510 | -0,2434 |
| lightgbm_mask_scale1 | 2 | 2,0616 | 7,4709 | 62,3053 | -0,0039 |
| lightgbm_mask_scale1 | 3 | 2,1413 | 6,7922 | 64,8665 | 0,5380 |
| sba | 1 | 2,0092 | 7,1870 | 60,4885 | -0,1745 |
| sba | 2 | 2,0422 | 7,4317 | 61,7193 | -0,1617 |
| sba | 3 | 2,0550 | 7,5944 | 62,2530 | -0,1541 |

Nguồn: `results/forecasting/metrics_horizon.csv`; bản trích xuất giữ nguyên scope của artifact. Đơn vị và phần trăm được ghi trong tiêu đề cột.


CatBoost mask+scale có MAE 2,0189, nhỏ hơn SBA 2,0355 trong scope này. Seasonal naive có thể tốt về RMSE nhưng không đồng thời tốt nhất MAE; metric nhạy khác nhau với spike và nhiều giá trị nhỏ. Baseline SBA/Croston vẫn cạnh tranh với pilot ML. Vì vậy RQ2 có câu trả lời **có điều kiện theo metric/model**, không phải “ML thắng mọi baseline”.

Các kết quả raw/mask/scaling cho thấy scaling hữu ích ở một số biến thể nhưng masking không nhất quán. Raw vẫn có historical stockout features; đối chứng raw–mask không phải ablation loại toàn bộ thông tin stockout. HPO hai trials/family, cùng selectedparams cho nhiều preprocessing variants, không chứng minh tuning đủ mạnh. Model cards và worst_cases.csv lưu các giới hạn và lỗi lớn, không loại các SKU đó khỏi bảng.

**Bảng 6.3. Historical quantile sau rearrangement**

| H | q | Số dự báo | Pinball (đơn vị) | Coverage (%) |
| --- | --- | --- | --- | --- |
| 1 | 0,1000 | 22.762 | 0,3269 | 36,7894 |
| 2 | 0,1000 | 22.762 | 0,3197 | 37,8130 |
| 3 | 0,1000 | 22.762 | 0,3230 | 37,8921 |
| 1 | 0,5000 | 22.762 | 0,9833 | 49,2356 |
| 2 | 0,5000 | 22.762 | 0,9962 | 51,7046 |
| 3 | 0,5000 | 22.762 | 1,0040 | 55,4477 |
| 1 | 0,9000 | 22.762 | 0,7648 | 87,2243 |
| 2 | 0,9000 | 22.762 | 0,7263 | 88,4984 |
| 3 | 0,9000 | 22.762 | 0,6903 | 91,1036 |

Nguồn: `results/forecasting/quantile_calibration.csv`; bản trích xuất giữ nguyên scope của artifact. Đơn vị và phần trăm được ghi trong tiêu đề cột.


Coverage không mặc nhiên bằng q, đặc biệt dữ liệu rời rạc có nhiều ties0. Rearrangement xử lý thứ tự phân vị nhưng không làm calibration tự đúng. Không dùng coverage test để recalibrate q. Pinball/crossing trước và sau được giữ ở artifacts, không chỉ báo số sau xử lý.

**Hình 6.1. Mean absolute SHAP của CatBoost mask+scale, rolling OOF H1 — đơn vị model scaled**

![SHAP rolling](figures/6_6_shap.png)

Nguồn: `results/forecasting/figures/shap_catboost_mask_scale1.png`, `feature_importance.csv`. Chú thích: 256 sample rows H1, fit cutoff 11/03/2024, sample origin 18/03/2024. Nhận xét: đây là mức đóng góp toàn sample của rolling model, không phải final weights/local explanation và không phải causal effect. Không so trị tuyệt đối scaled/unscaled như cùng đơn vị.

## 6.3. Policy validation và simulated initial state

**Bảng 6.4. Policy trên 20 tuần historical evaluation**

| Policy | Cost (EUR) | Holding (EUR) | Shortage (EUR) | Fill (%) | Lost units | Tồn/SKU-tuần |
| --- | --- | --- | --- | --- | --- | --- |
| fixed_wos | 21.201,6000 | 12.711,6000 | 8.490,0000 | 78,6372 | 8.490 | 5,3053 |
| official | 18.623,0000 | 12.628,0000 | 5.995,0000 | 84,9152 | 5.995 | 5,2705 |
| order_up_to | 18.571,2000 | 8.188,2000 | 10.383,0000 | 73,8740 | 10.383 | 3,4174 |
| projected | 18.501,2000 | 10.087,2000 | 8.414,0000 | 78,8284 | 8.414 | 4,2100 |
| quantile | 20.025,0000 | 12.608,0000 | 7.417,0000 | 81,3371 | 7.417 | 5,2621 |
| safety_stock | 18.571,2000 | 8.188,2000 | 10.383,0000 | 73,8740 | 10.383 | 3,4174 |

Nguồn: `results/policy_validation/evaluation_comparison.csv`; bản trích xuất giữ nguyên scope của artifact. Đơn vị và phần trăm được ghi trong tiêu đề cột.


Các policy dùng chung historical demand path, initial state và warm-up; evaluation không kế thừa lợi thế từ một policy tune tốt hơn. State xuất phát từ zero rồi warm-up bằng common MA13 theo protocol, không phải kho doanh nghiệp. Projected có cost nhỏ nhất trong sáu family-winners của đoạn evaluation, nhưng mức giảm không đi kèm fill rate tốt hơn benchmark. Safety k0 trùng order-up-to; không sửa k chỉ để tạo khác biệt hiển thị.

**Hình 6.2. Cost–service trade-off trên historical policy evaluation — EUR và fill rate%**

![Trade-off policy](figures/6_5_tradeoff.png)

Nguồn: `results/policy_validation/cost_service_evaluation.png`, `evaluation_comparison.csv`. Chú thích: các điểm là cấu hình đã khóa sau tuning; điểm safety/order-up-to có thể trùng. Nhận xét: cost thấp nhất không tối ưu đồng thời service; nếu thêm minimum fill constraint phải lập protocol chọn mới, không đổi mục tiêu sau xem kết quả.

## 6.4. Benchmark reproduction và Official Test

Original benchmark chạy nguyên theo README ở Phase 2 cho score 4.334,0 EUR; Week 1–2 setup 913,8 EUR tách riêng. Canonical Official Test dùng initial state nguồn chung, lead time2, review1, orders1–6, score3–8. Trước reveal mỗi tuần, tất cả quyết định được ghi file/hash. QA Phase 11 replay cùng đơn lưu để kiểm parity, không tạo policy mới. Từng bộ có 47.920 cells đối chiếu, quantity exact, tolerance cost1e−9.

**Bảng 6.5. Kết quả Official Test, chi phí Week3–8**

| EXP | Forecast | Policy | Cost (EUR) | Holding (EUR) | Shortage (EUR) | Fill (%) | Giảm cost (%) | MAE (đơn vị) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EXP01 | official | official | 4.334,0000 | 3.256,0000 | 1.078,0000 | 89,7490 | 0,0000 | 1,6540 |
| EXP02 | ma_26 | order_up_to | 4.085,4000 | 2.448,4000 | 1.637,0000 | 84,4332 | 5,7360 | 1,8202 |
| EXP03 | croston | order_up_to | 4.012,4000 | 1.939,4000 | 2.073,0000 | 80,2872 | 7,4204 | 1,7324 |
| EXP03B | sba | order_up_to | 4.045,2000 | 1.737,2000 | 2.308,0000 | 78,0525 | 6,6636 | 1,7155 |
| EXP04 | lightgbm_raw_scale0 | order_up_to | 4.824,6000 | 2.307,6000 | 2.517,0000 | 76,0650 | -11,3198 | 1,9294 |
| EXP04S | lightgbm_raw_scale1 | order_up_to | 4.110,2000 | 1.747,2000 | 2.363,0000 | 77,5295 | 5,1638 | 1,7203 |
| EXP05 | catboost_raw_scale0 | order_up_to | 4.715,8000 | 2.065,8000 | 2.650,0000 | 74,8003 | -8,8094 | 1,8708 |
| EXP05MS | catboost_mask_scale1 | order_up_to | 4.296,2000 | 1.564,2000 | 2.732,0000 | 74,0205 | 0,8722 | 1,7126 |
| EXP05S | catboost_raw_scale1 | order_up_to | 4.290,0000 | 1.519,0000 | 2.771,0000 | 73,6497 | 1,0152 | 1,6968 |
| EXP06 | lightgbm_mask_scale0 | order_up_to | 4.853,6000 | 2.338,6000 | 2.515,0000 | 76,0841 | -11,9889 | 1,9708 |
| EXP06S | lightgbm_mask_scale1 | order_up_to | 4.065,0000 | 1.780,0000 | 2.285,0000 | 78,2712 | 6,2067 | 1,7418 |
| EXP07 | lightgbm_mask_scale0 | safety_stock | 4.853,6000 | 2.338,6000 | 2.515,0000 | 76,0841 | -11,9889 | 1,9708 |
| EXP08 | lightgbm_mask_scale0 | quantile | 4.750,6000 | 3.050,6000 | 1.700,0000 | 83,8342 | -9,6124 | 1,9708 |
| EXP08N | lightgbm_mask_scale0 | quantile | 4.749,4000 | 3.050,4000 | 1.699,0000 | 83,8437 | -9,5847 | 1,9708 |
| EXP10 | lightgbm_raw_scale0 | projected | 4.393,4000 | 2.601,4000 | 1.792,0000 | 82,9593 | -1,3706 | 1,9294 |
| EXP11 | lightgbm_raw_scale0 | fixed_wos | 4.940,8000 | 3.365,8000 | 1.575,0000 | 85,0228 | -14,0009 | 1,9294 |

Nguồn: `results/official_test/20261127T195727_7863611b/comparison.csv`; bản trích xuất giữ nguyên scope của artifact. Đơn vị và phần trăm được ghi trong tiêu đề cột.


**Bảng 6.6. Chi phí từng tuần; Week1–2 chỉ là setup**

| EXP | W1 (EUR) | W2 (EUR) | W3 (EUR) | W4 (EUR) | W5 (EUR) | W6 (EUR) | W7 (EUR) | W8 (EUR) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EXP01 | 380,6 | 533,2 | 784,8 | 915,4 | 733,2 | 603,2 | 604,0 | 693,4 |
| EXP02 | 380,6 | 533,2 | 623,2 | 1.013,4 | 620,8 | 613,6 | 601,6 | 612,8 |
| EXP03 | 380,6 | 533,2 | 789,4 | 1.030,6 | 566,0 | 572,6 | 513,0 | 540,8 |
| EXP03B | 380,6 | 533,2 | 853,6 | 1.035,0 | 570,8 | 581,8 | 481,8 | 522,2 |
| EXP04 | 380,6 | 533,2 | 1.121,6 | 1.080,2 | 628,2 | 824,6 | 567,6 | 602,4 |
| EXP04S | 380,6 | 533,2 | 882,6 | 1.029,8 | 587,6 | 597,4 | 483,0 | 529,8 |
| EXP05 | 380,6 | 533,2 | 1.169,2 | 1.023,0 | 615,0 | 789,4 | 529,4 | 589,8 |
| EXP05MS | 380,6 | 533,2 | 1.131,6 | 1.018,0 | 596,8 | 598,4 | 438,4 | 513,0 |
| EXP05S | 380,6 | 533,2 | 1.115,6 | 1.035,8 | 575,2 | 618,6 | 437,2 | 507,6 |
| EXP06 | 380,6 | 533,2 | 1.170,0 | 1.058,0 | 633,8 | 826,8 | 558,0 | 607,0 |
| EXP06S | 380,6 | 533,2 | 878,0 | 1.025,2 | 576,0 | 595,4 | 467,2 | 523,2 |
| EXP07 | 380,6 | 533,2 | 1.170,0 | 1.058,0 | 633,8 | 826,8 | 558,0 | 607,0 |
| EXP08 | 380,6 | 533,2 | 866,2 | 1.033,2 | 757,8 | 748,6 | 634,8 | 710,0 |
| EXP08N | 380,6 | 533,2 | 866,2 | 1.033,2 | 756,8 | 748,4 | 634,8 | 710,0 |
| EXP10 | 380,6 | 533,2 | 770,2 | 1.021,8 | 636,0 | 676,0 | 618,6 | 670,8 |
| EXP11 | 380,6 | 533,2 | 903,2 | 1.053,6 | 708,8 | 789,8 | 734,4 | 751,0 |

Nguồn: `results/official_test/20261127T195727_7863611b/weekly_costs.csv`; bản trích xuất giữ nguyên scope của artifact. Đơn vị và phần trăm được ghi trong tiêu đề cột.


**Bảng 6.7. Forecast metric Official Test theo H, không cùng support tuần với score**

| EXP | H | Số dự báo | MAE | RMSE | WAPE (%) | Bias |
| --- | --- | --- | --- | --- | --- | --- |
| EXP01 | 1 | 3.594 | 1,6509 | 3,9198 | 54,2109 | -0,0051 |
| EXP01 | 2 | 3.594 | 1,6789 | 3,9794 | 55,8180 | 0,1352 |
| EXP01 | 3 | 3.594 | 1,6323 | 3,9500 | 55,7847 | 0,0438 |
| EXP03 | 1 | 3.594 | 1,7019 | 3,7866 | 55,8859 | 0,0544 |
| EXP03 | 2 | 3.594 | 1,7452 | 4,0500 | 58,0238 | 0,0920 |
| EXP03 | 3 | 3.594 | 1,7500 | 4,1318 | 59,8088 | 0,1738 |
| EXP06S | 1 | 3.594 | 1,7624 | 4,1092 | 57,8723 | -0,2108 |
| EXP06S | 2 | 3.594 | 1,7527 | 4,0197 | 58,2719 | -0,1346 |
| EXP06S | 3 | 3.594 | 1,7104 | 3,9913 | 58,4551 | 0,1718 |

Nguồn: `results/official_test/20261127T195727_7863611b/forecast_metrics_horizon.csv`; bản trích xuất giữ nguyên scope của artifact. Đơn vị và phần trăm được ghi trong tiêu đề cột.


Croston+order-up-to đạt 4.012,4 EUR, giảm 321,6 EUR, tương ứng 7,4204% so benchmark. Nhưng fill từ 89,7490% giảm còn 80,2872%, tức 9,4618 điểm phần trăm. Holding giảm còn 1.939,4 EUR trong khi shortage tăng thành 2.073,0 EUR. Đây là đánh đổi theo đúng đơn giá VN2, không tuyên bố lợi ích kinh doanh mọi mặt.

ML tốt nhất trong tập đã khóa là EXP06S với 4.065,0 EUR; vẫn không vượt Croston. Một số ML và quantile hybrid thua benchmark. Benchmark có MAE pooled thấp nhưng không cost thấp nhất, trả lời RQ4 rằng hai mục tiêu không tương đương. H1 forecast nhắm Week 1–6, H2 Week 2–7, H3 Week 3–8; pooledforecast support không hoàn toàn trùng score Week 3–8, nên không quy kết chênh lệch cost chỉ từ một MAE chung.

**Hình 6.3. Actual và forecast tổng theo tuần — đơn vị hàng/tuần**

![Actual vs Forecast](figures/6_1_actual.png)

Nguồn: `reports/final_experiments/20261127T195727_7863611b/actual_forecast.png`, saved forecasts/actuals. Chú thích: đường theo experiment trong legend, actual là quan sát đã reveal để hậu kiểm. Nhận xét: tổng có thể che triệt tiêu sai số giữa SKU; không dùng biểu đồ hậu kiểm để retune.

**Hình 6.4. Cơ cấu holding và shortage cost — EUR, Week 3–8**

![Cơ cấu cost](figures/6_2_cost.png)

Nguồn: `reports/final_experiments/20261127T195727_7863611b/cost_breakdown.png`, comparison.csv. Nhận xét: giảm giữ tồn có thể bị bù bởi tăng lost sales; phải đọc cả hai phần thay vì chỉ thứ hạng tổng.

**Hình 6.5. Diễn biến tồn kho mô phỏng — đơn vị theo tuần**

![Tồn kho](figures/6_3_inventory.png)

Nguồn: `reports/final_experiments/20261127T195727_7863611b/inventory_trajectory.png`, inventory_paths.parquet. Nhận xét: tuần cuối không có đơn mới, finite horizon và pipeline ảnh hưởng kết quả; không coi đây là tồn kho realtime doanh nghiệp.

## 6.5. Ablation, sensitivity và ổn định

**Bảng 6.8. Ablation: variant trừ reference**

| Reference | Variant | So sánh | Δcost (EUR) | Δfill (điểm %) | ΔMAE |
| --- | --- | --- | --- | --- | --- |
| EXP04 | EXP06 | masking, LightGBM/no-scale | 29,0000 | 0,0190 | 0,0414 |
| EXP04 | EXP04S | scaling, LightGBM/raw | -714,4000 | 1,4644 | -0,2090 |
| EXP06 | EXP06S | scaling, LightGBM/mask | -788,6000 | 2,1871 | -0,2289 |
| EXP05 | EXP05S | scaling, CatBoost/raw | -425,8000 | -1,1506 | -0,1741 |
| EXP05S | EXP05MS | masking, CatBoost/scale | 6,2000 | 0,3709 | 0,0158 |
| EXP06 | EXP07 | safety k0 negative control | 0,0000 | 0,0000 | 0,0000 |
| EXP06 | EXP08 | quantile hybrid policy | -103,0000 | 7,7501 | 0,0000 |
| EXP08 | EXP08N | no updated stock flags | -1,2000 | 0,0095 | 0,0000 |
| EXP04 | EXP05 | model family/raw/no-scale | -108,8000 | -1,2647 | -0,0585 |

Nguồn: `results/ablation/20261127T195727_7863611b/official_ablation.csv`; bản trích xuất giữ nguyên scope của artifact. Đơn vị và phần trăm được ghi trong tiêu đề cột.


Δ là variant−reference, fill difference được đổi sang điểm phần trăm. Safetyk0 là negative control hợp lệ. EXP08 là hybrid masked point/raw quantile, không một quantile model stockout-aware mới. EXP08 N khóa cờ tại Week 0; chênh lệch nhỏ trong scope này không chứng minh stockout flag luôn không quan trọng. RQ3 có câu trả lời: không có cải thiện nhất quán cho mọi cách xử lý; scaling và masking phải được đánh giá riêng theo cấu hình.

**Hình 6.6. What-if đơn giá chi phí của Croston — EUR, giữ nguyên quyết định**

![Sensitivity cost](figures/6_4_heatmap.png)

Nguồn: `results/sensitivity/20261127T195727_7863611b/heatmap_EXP03.png`, `cost_sensitivity.csv`. Chú thích: mỗi ô tái tính cost trên cùng path, không tối ưu lại. Nhận xét: đổi tỷ lệ phạt thiếu/giữ có thể đảo ưu thế; không trình bày là official score mới hay policy đã thích nghi với đơn giá mới.

**Bảng 6.9. What-if lead time trên lịch sử, không phải Official Test**

| L (tuần) | L+R (tuần) | Cost (EUR) | Pipeline cuối (đơn vị) |
| --- | --- | --- | --- |
| 1 | 2 | 4.166,8 | 1.357 |
| 2 | 3 | 5.457,4 | 2.557 |
| 3 | 4 | 6.808,4 | 3.728 |

Nguồn: `results/sensitivity/20261127T195727_7863611b/lead_time_sensitivity.csv`; bản trích xuất giữ nguyên scope của artifact. Đơn vị và phần trăm được ghi trong tiêu đề cột.


Leadtime sensitivity chạy riêng trên tám tuần historical cuối, MA26/protectionL+1,26 tuần warm-up thích hợp từng L. Đây là thay đổi cảL và rule protection tương ứng, không tác động nhân quả riêng L. Không dùng pipelineL2 choL1/L3 hoặc tạo H4 từ mô hình chỉ H1–H3.

**Bảng 6.10. Độ ổn định mức giảm chi phí qua các block historical**

| experiment | mean | std | min | max |
| --- | --- | --- | --- | --- |
| EXP01 | 0,0000 | 0,0000 | 0,0000 | 0,0000 |
| EXP02 | 0,0307 | 0,1824 | -0,2763 | 0,1853 |
| EXP03 | 0,0334 | 0,1641 | -0,2400 | 0,1612 |
| EXP03B | 0,0336 | 0,1770 | -0,2713 | 0,1536 |
| EXP04 | 0,0025 | 0,1346 | -0,2354 | 0,0843 |
| EXP04S | 0,0941 | 0,0988 | -0,0631 | 0,1965 |
| EXP05 | -0,0236 | 0,1055 | -0,1823 | 0,0647 |
| EXP05MS | 0,0937 | 0,1006 | -0,0705 | 0,1817 |
| EXP05S | 0,0842 | 0,0974 | -0,0706 | 0,1794 |
| EXP06 | -0,0133 | 0,1289 | -0,2341 | 0,0740 |
| EXP06S | 0,0756 | 0,1116 | -0,1046 | 0,1740 |
| EXP07 | -0,0133 | 0,1289 | -0,2341 | 0,0740 |
| EXP08 | -0,0774 | 0,0950 | -0,1590 | 0,0332 |
| EXP10 | 0,0078 | 0,0968 | -0,1319 | 0,1023 |
| EXP11 | -0,1275 | 0,1397 | -0,2745 | 0,0647 |

Nguồn: `results/ablation/20261127T195727_7863611b/stability_summary.csv`; bản trích xuất giữ nguyên scope của artifact. Đơn vị và phần trăm được ghi trong tiêu đề cột.


`mean/std/min/max` trong bảng là thống kê tỷ lệ giảm cost qua historical blocks của script ablation, không confidence interval và không phải kiểm định độc lập. Có các block kém hơn benchmark, nên không dùng mean làm bảo đảm tương lai. Nghiên cứu không có bootstrap confidence interval hoặc significance test đã chạy; không tự thêm p-value.

## 6.6. Error analysis, phần mềm và tái lập

Các lỗi lớn được lưu theo absoluteerror trong `results/forecasting/worst_cases.csv`; residual=prediction−actual. Nhu cầu spike, thay đổi mức và zero kéo dài là các tình huống khó, nhưng chưa có nhãn nguyên nhân khuyến mãi/cầu thật để khẳng định causal explanation. Aggregate theo store/product/pattern cần đọc cùng support và sample size; không bỏ chuỗi xấu nhằm cải thiện metric.

QA Phase 11 có 218 tests, 0 failures, 0 errors, 0 skips; ba warnings dependency còn ghi rõ. Mypy28 source và realStreamlit 28 interactions/6 downloads đạt. DB đối soát 1.502.292 forecast rows và 818 metrics với nguồn, không chỉ counts. Các trường hợp zero/missing/short/pipeline/lead time/crossing/WAPE0/empty UI/missingartifact được kiểm tra hoặc công khai unsupported. CatBoost globalpool toàn constant chưa có fallback; missing ADI v1 cóv2 riêng, không thay frozenmodel.

Cleanvenv Phase 11 thực chạy data→baseline→train→evaluate trong 583,01 giây; 546.288 baseline và 751.146 ML/quantilepredictions khớp, maxpredictiondiff bằng 0. Đây là supplied asset bundle trên Windows, không bareGitclone/offline/crossplatform. Browservisualchecks thuộc Phase 10; Phase 11 chỉ runtime/AppTest/API. Phase 12 không tự nhận đã chạy lại toàn bộ pytest hay retrain: dùng XML/report đã lưu và kiểm chứng tài liệu mới, chi tiết kết quả documentvalidation ở phụ lục.

## 6.7. Độ tin cậy và hạn chế suy luận

Run kỹ thuật `20261127T195213_368dcc4b` bị dừng sau reveal Week 1–3 vì nhánh quantile thiếu cờ chưa được che đúng; run hoàn chỉnh được tạo với source/manifest mới sau correction và regression. Model/hyperparameters giữ nguyên, lỗi và run cũ được lưu. Benchmark/parity các phase trước cũng đã tiếp xúc test. Vì vậy không gọi finalrun là kiểm thử chưa từng phơi lộ hoàn toàn, dù chưa thấy lựa chọn tham số bằng test trong artifacts kiểm tra.

Test ngắn, một seed nghiên cứu, tuning nhỏ, censoring và Master không effective dates giới hạn tổng quát hóa. Reproducibility và simulatorparity chứng minh nhất quán kỹ thuật trong phạm vi, không chứng minh nhu cầu thật, superiority thống kê hoặc readiness production. Mỗi kết luận RQ phải giữ các điều kiện này; Chương 7 tổng hợp câu trả lời và hướng khắc phục.


---

# Chương 7. Kết luận và hướng phát triển

## 7.1. Tóm tắt kết quả đạt được

Đồ án đã hiện thực một chuỗi xử lý từ dữ liệu tới quyết định và giao diện nghiên cứu, thay vì chỉ huấn luyện một bộ dự báo. Historical 157 tuần được chuẩn hóa, giữ 599 cặp thực tế, kiểm tra nguồn/miền/khóa và cắt thông tin theo thời gian. Baseline, global ML và quantile được so trên cùng forecast keys; policy và simulator xét pipeline/lost sales; SQLite lưu context và Streamlit hỗ trợ truy vấn/giải thích/What-if.

Trong tập Official Test đã khóa, Croston+order-up-to có cost 4.012,4 EUR so benchmark 4.334,0 EUR, nhưng fill rate thấp hơn 9,4618 điểm phần trăm. ML tốt nhất của tập có cost 4.065,0 EUR, không vượt Croston. Kết quả này cho thấy đóng góp không nên được mô tả là “mô hình phức tạp luôn tốt hơn”, mà là khả năng đo và giải thích một đánh đổi bằng hệ thống có kiểm chứng.

## 7.2. Trả lời câu hỏi nghiên cứu

**Bảng 7.1. Câu hỏi–kết luận–bằng chứng–điều kiện áp dụng**

| RQ | Kết luận có bằng chứng | Nguồn và giới hạn |
|---|---|---|
| RQ1 | VN2 có nhiều zero và chuỗi gián đoạn, khác quy mô; zero khác missing/stockout. | Chương 3, EDA/cross-tab; clean source không làm latent demand quan sát được |
| RQ2 | Một số global ML cải thiện MAE so SBA: CatBoost mask+scale 2,0189 so 2,0355. Không thắng mọi baseline/mọi metric. | Bảng 6.1–6.2; pilot HPO, cadence refit khác nhau, không significance claim |
| RQ3 | Không có lợi ích masking/scaling đồng nhất cho mọi family/scope; scaling hữu ích trong một số đối chứng, masking có thể làm cost xấu hơn. | Bảng 6.1/6.8; raw vẫn có stockout features; weight/imputation chưa có thí nghiệm tương đương |
| RQ4 | Accuracy, cost và service không cùng một mục tiêu; cost thấp hơn có thể fill rate thấp hơn. | Bảng 6.4–6.7, Hình 6.4; chi phí quy định VN2, không suy ra lợi nhuận thực |
| RQ5 | Canonical Windows pipeline có thể tái lập và DSS hoạt động trong các phép kiểm đã chạy; provenance/cutoff/parity có bằng chứng. | QA 218 tests, clean retrain, DB reconciliation và smoke; không production/bare clone/chứng nhận đa nền tảng |

Nguồn: bảng/hình/artifacts được truy vết ở `evidence_ledger.json`, `table_manifest.json`, QA reports. Các câu trả lời là tổng hợp bằng chứng đã có; không khẳng định quan hệ nhân quả hay điều kiện ngoài thiết kế thực nghiệm.

## 7.3. Đóng góp thực tế của đồ án

Đóng góp thứ nhất là chuẩn hóa dữ liệu và contract thời gian giúp tránh lặp snapshot, mất cặp hoặc dùng stockout flag tương lai. Thứ hai là bộ đối chứng dự báo–policy nối accuracy với chi phí, trình bày cả kết quả không cải thiện và giảm service. Thứ ba là simulator riêng có oracle thủ công/parity và trace quyết định. Thứ tư là database/DSS có source context và cảnh báo scope. Thứ năm là bằng chứng QA và tái lập, gồm việc giữ lỗi/giới hạn chưa sửa thay vì làm sạch lịch sử nghiên cứu.

Các thuật toán lõi và rule benchmark thuộc nguồn tham khảo/chính thức; đồ án không nhận đó là phát minh. Winner report là tham khảo ý tưởng, không model được tái lập nguyên. Không có bằng chứng đủ để tuyên bố novelty toàn cầu, best possible policy hay đạt yêu cầu triển khai doanh nghiệp.

## 7.4. Hạn chế

Không biết latent demand và độ chính xác cờ; Master thiếu effective dates; thiếu giá/promotion/listing và ràng buộc vận hành khác VN2. Validation/Test ngắn và chồng horizon, ngân sách tính toán nhỏ; test đã có prior exposure cùng technical rerun được công khai. Policy grid hữu hạn, không service constraint, không Monte Carlo. Frozen runner có knobs hardcode và ADI v1 missing contract; CatBoost constant pool chưa hỗ trợ fallback. UI local, không auth/RBAC/load/SLA hoặc kiểm toán bảo mật sản xuất.

Mẫu trường/thông tin cá nhân/quy định nộp chưa cung cấp, nên bộ tài liệu hiện là **bản thảo nghiên cứu đầy đủ theo nội dung đã thực hiện**, chưa phải bản in nộp đã được duyệt. Thời lượng script 15 phút là phân bổ dự kiến, cần rehearsal. Không thay lời phê duyệt của giảng viên bằng kết quả kiểm thử phần mềm.

## 7.5. Hướng phát triển và thứ tự ưu tiên

Ưu tiên gần là chốt template/rubric, rà soát số liệu và diễn tập tái lập/demo cùng giảng viên. Về kỹ thuật, cần version hóa trainer thật sự đọc config, constant-target fallback có contract, test nguồn missing với v2 và refactor coupling mà giữ regression. Các thay đổi ảnh hưởng phương pháp phải dùng protocol mới; test hiện có đã được quan sát nên không được gọi kết quả tiếp là test mới độc lập.

Về nghiên cứu, cần tập kiểm định thời gian mới hoặc dữ liệu doanh nghiệp có actual availability/promotion/giá, ngân sách tuning lớn hơn và uncertainty được calibration. Có thể thiết kế service constraint, blocked/hierarchical bootstrap phù hợp phụ thuộc, hoặc scenario joint distribution choMonte Carlo nhưng phải kiểm seed/convergence/cost trước khi đánh giá. Đây đều là hướng tiếp theo, không kết quả đã đạt.

Về ứng dụng, cần kiểm thử người dùng, quyền truy cập thật, tải/concurrency và quyền phân phối tài sản trước public deployment. Đồ án dừng ở hệ thống nghiên cứu có bằng chứng; việc đưa vào vận hành thực cần bài toán và tiêu chí nghiệm thu riêng.


---

# Tài liệu tham khảo

**APA 7 tạm thời**, do chưa có quy định trích dẫn của trường. Ngày xác minh29/11/2026. Nguồn phương pháp không phải nguồn số liệu thực nghiệm của đồ án. Không đưa tài liệu chưa xác minh vào danh mục để tăng số lượng. DOI của bài tạp chí được kiểm tra qua Crossref; trường metadata không nhất quán được đối chiếu với bản gốc. Nguồn nội bộ được dẫn bằng đường dẫn artifact và SHA-256 trong evidence ledger.

<a id="catdocs"></a>
CatBoost. (n.d.). *How training is performed*. Retrieved November 29, 2026, from https://catboost.ai/docs/en/concepts/algorithm-main-stages

<a id="croston1972"></a>
Croston, J. D. (1972). Forecasting and stock control for intermittent demands. *Operational Research Quarterly, 23*(3), 289–303. https://doi.org/10.1057/jors.1972.50

<a id="hyndman2021"></a>
Hyndman, R. J., & Athanasopoulos, G. (2021). *Forecasting: Principles and practice* (3rd ed.). OTexts. https://otexts.com/fpp3/

<a id="ke2017"></a>
Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q., & Liu, T.-Y. (2017). LightGBM: A highly efficient gradient boosting decision tree. *Advances in Neural Information Processing Systems, 30*. https://proceedings.neurips.cc/paper/2017/hash/6449f44a102fde848669bdd9eb6b76fa-Abstract.html

<a id="koenker1978"></a>
Koenker, R., & Bassett, G., Jr. (1978). Regression quantiles. *Econometrica, 46*(1), 33–50. https://doi.org/10.2307/1913643

<a id="lgbmdocs"></a>
LightGBM. (n.d.). *Parameters*. Retrieved November 29, 2026, from https://lightgbm.readthedocs.io/en/stable/Parameters.html

<a id="mit2014"></a>
MIT OpenCourseWare. (2014). *Newsvendor inventory problem* [Lecture notes, 15.772J D-Lab: Supply Chains]. https://ocw.mit.edu/courses/15-772j-d-lab-supply-chains-fall-2014/resources/mit15_772jf14_newsboy/

<a id="optunadocs"></a>
Optuna. (n.d.). *optuna.samplers.TPESampler*. Retrieved November 29, 2026, from https://optuna.readthedocs.io/en/stable/reference/samplers/generated/optuna.samplers.TPESampler.html

<a id="prok2018"></a>
Prokhorenkova, L., Gusev, G., Vorobev, A., Dorogush, A. V., & Gulin, A. (2018). CatBoost: Unbiased boosting with categorical features. *Advances in Neural Information Processing Systems, 31*. https://proceedings.neurips.cc/paper/2018/hash/14491b756b3a51daac41c24863285549-Abstract.html

<a id="supchainsnd"></a>
SupChains. (n.d.). *VN2 inventory competition*. Retrieved November 29, 2026, from https://supchains.com/vn2-inventory-competition/

<a id="sba2005"></a>
Syntetos, A. A., & Boylan, J. E. (2005). The accuracy of intermittent demand estimates. *International Journal of Forecasting, 21*(2), 303–314. https://doi.org/10.1016/j.ijforecast.2004.10.001

<a id="sbc2005"></a>
Syntetos, A. A., Boylan, J. E., & Croston, J. D. (2005). On the categorization of demand patterns. *Journal of the Operational Research Society, 56*(5), 495–503. https://doi.org/10.1057/palgrave.jors.2601841

<a id="szablowski2026"></a>
Szabłowski, B. (2026). *One global model, many behaviors: Stockout-aware feature engineering and dynamic scaling for multi-horizon retail demand forecasting with a cost-aware ordering policy (VN2 winner report)* [Preprint]. arXiv. https://doi.org/10.48550/arXiv.2601.18919

## Mức kiểm chứng và cách dùng

Tên tác giả/title/năm của LightGBM/CatBoost đối chiếu proceedings gốc. Croston/SBC/SBA/quantile có metadata Crossref tại `source_verification/crossref_metadata.json`; bài quantile Crossref chỉ ghi trang bắt đầu33, dải33–50 được đối chiếu PDF bài gốc từ Berkeley và bản ghi BLS. Croston dùng tên tạp chí lịch sử *Operational Research Quarterly*, khác tên series hiện nay trên publisher. Không dùng năm publisher upload2017 thay năm xuất bản1972/2005.

Một số full text publisher bị403; không tuyên bố đã truy cập toàn văn qua paywall. Nội dung triển khai công thức được đối chiếu source dự án, textbook và những phần tài liệu thực truy cập; bibliography không thay bằng chứng chạy code. Trang FPP3 cập nhật liên tục; dùng năm ấn bản2021 và ghi ngày truy cập trong hồ sơ nguồn. MIT ghi giảng viên Stephen Graves; PDF lecture notes đã mở để đối chiếu công thức newsvendor. Winner report là tham khảo thiết kế, không phải thuật toán được tái lập nguyên vẹn hoặc nguồn kết quả đồ án.
