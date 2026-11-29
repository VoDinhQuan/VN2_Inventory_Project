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
