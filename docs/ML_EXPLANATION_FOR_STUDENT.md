# Giải thích Machine Learning cho sinh viên

## 1. Bài toán trong một phút

Với từng cặp cửa hàng–sản phẩm, hệ thống đọc các tuần đã biết để dự báo lượng bán của một, hai và ba tuần tiếp theo. Dự báo được chuyển thành lượng đặt sau khi trừ hàng đang có và hàng đang về. Simulator kiểm tra đơn đó tạo ra tồn cuối, mất bán hàng và chi phí như thế nào. Website trình bày kết quả và giải thích đầu vào của từng đơn.

Machine Learning không trực tiếp biết “nhu cầu thật”. Mục tiêu đánh giá là doanh số quan sát; dữ liệu đó có thể thấp hơn nhu cầu tiềm ẩn khi hết hàng. Trong mô phỏng VN2, sales CSV được dùng làm demand đầu vào theo quy ước bài toán.

## 2. Mười bước của pipeline hiện có

| Bước | Câu cần giải thích được |
|---|---|
| Thu thập | Dữ liệu VN2 và simulator chính thức được giữ nguyên; không tự nhận diện nhà bán lẻ ẩn danh |
| Kiểm định | Đúng khóa thực, lịch tuần, kiểu dữ liệu và SHA trước khi xử lý |
| Tiền xử lý | Giữ raw sales; cắt tại as-of; phân biệt zero, missing và cờ hết hàng |
| Feature | Biến những tuần đã biết thành các cột mô hình có thể học |
| Chia thời gian | Huấn luyện trước, đánh giá sau; không random split |
| Học mô hình | LightGBM/CatBoost học chung nhiều chuỗi, mỗi horizon một estimator |
| Dự báo | H1–H3 không âm, cùng đơn vị hàng; không làm tròn trước khi tính sai số |
| Ra đơn | Target trừ inventory position, clip không âm và làm tròn lên |
| Mô phỏng | Nhận hàng, phục vụ, lost sales, tồn cuối, chi phí |
| Hiển thị | SQLite/artifacts và cache; thay bộ lọc không fit lại mô hình |

## 3. Origin, horizon và cutoff

Gọi (o) là tuần cuối đã hoàn tất và đã biết dữ liệu. Dự báo (\hat y_{o+h|o}) có tuần đích (o+h), với (h=1,2,3). Khi training tại cutoff (c), cả nhãn phải thỏa (o+h\le c), không chỉ kiểm (o\le c).

Trong code, `lag_1` là sales mới nhất tại origin (o), `lag_2` là (o-1). Tên này không có nghĩa lấy dữ liệu tương lai: dự báo đang nhắm (o+h). Lịch của tuần đích đã biết trước, còn sales/cờ stockout của tuần đích chưa được phép biết.

Tổng lịch sử được chia 117 tuần initial training và 40 tuần cuối để rolling validation. Có 38 origins dùng chung để H1–H3 đều có nhãn; hợp các tuần đích phủ 40 tuần cuối. Baseline cập nhật mỗi tuần; ML refit mỗi 12 origins, không được mô tả là cùng cadence. Final weights fit đến hết 157 tuần lịch sử và cố định trong test.

## 4. Tám nhóm đặc trưng

| Nhóm | Ví dụ trong code | Ý nghĩa và giới hạn |
|---|---|---|
| Lag | 1,2,3,4,8,13,26,52 | Mức bán đã biết của chính chuỗi; thiếu lịch sử thì NA |
| Rolling | mean/median/std/min/max, cửa sổ 4/13/26 | Mức và biến động gần đây; cửa sổ kết thúc tại origin |
| Trend | mean4 − mean13 | Mức gần đây tăng/giảm so với nền dài hơn |
| Calendar | tuần ISO, năm, sin/cos | Lịch của tuần đích được biết trước, không phải actual tương lai |
| Stockout | tỷ lệ False, tỷ lệ cờ thiếu | Thông tin khả dụng as-of; không cho biết lượng cầu mất |
| Scaling | scale từ tối đa 53 tuần đã biết | Đưa chuỗi khác quy mô về mức dễ học; scale không nhỏ hơn 1 |
| Categorical | Store, Product, hierarchy | Mã danh mục, không coi ID lớn hơn là nhu cầu lớn hơn |
| Gián đoạn | zero ratio, weeks since positive, ADI as-of | Tần suất và khoảng cách phát sinh bán hàng |

Nhóm hierarchy được gộp vào categorical cho dễ trình bày; không xóa cột gốc. Master là snapshot thiếu effective dates, nên không khẳng định đã kiểm được mọi thay đổi hierarchy trong quá khứ. ADI V1 có giới hạn khi dữ liệu thiếu; dataset hiện tại đủ lịch, correction V2 chưa thay vào model đóng băng.

Nếu scaling bật, `lag`/rolling/trend được chia cho scale của origin; target huấn luyện cũng chia cùng scale. Sau dự báo nhân lại scale rồi clip ở 0. Bản thân `scale` vẫn có trong input schema. Không dùng scale fit trên toàn tương lai.

## 5. Raw và masking

`raw` giữ sales làm effective sales và nhãn. `mask` biến sales tại cờ `In Stock=False` đã biết thành NA trong effective series; nhãn bị mask không tham gia fit. Quy tắc không chỉ áp dụng cho sales bằng 0. Raw vẫn có thể chứa các stockout-aware features đã biết; “raw” không có nghĩa xóa mọi thông tin cờ khỏi input.

Số 0 với cờ True là một quan sát bán 0; cờ False cho thấy nghi ngờ bị giới hạn cung ứng, không đo được lost demand. Missing giữ riêng. Historical imputation/weighting vẫn nằm ở phần nâng cao; năm cấu hình chính không được gọi là đã phục hồi chính xác nhu cầu mất.

## 6. Hai đối chứng dễ giải thích

**MA26:** lấy trung bình 26 tuần cuối và dùng mức đó cho cả H1–H3. Ưu điểm là ít tham số và dễ trình bày; nhược điểm là phản ứng chậm khi mức bán đổi. Implementation dùng phần lịch sử có sẵn nếu chuỗi ngắn, nhưng dữ liệu chính đã có đủ lịch.

**Croston:** theo dõi riêng kích thước lần bán dương z và khoảng cách giữa các lần bán p. Khi xuất hiện sự kiện mới, cập nhật `z ← α·y + (1−α)·z` và `p ← α·Δ + (1−α)·p`; forecast bằng `z/p`. Δ là số tuần giữa các sự kiện dương. Alpha đang khóa là 0,1. Implementation khởi tạo tại lần dương đầu, khoảng cách đầu bằng vị trí đầu cộng 1. Chuỗi toàn 0 được dự báo 0. Đây là cách phù hợp để thử với nhu cầu gián đoạn, không bảo đảm thắng mọi chuỗi.

Official Benchmark là đối chứng khác với MA26: có xử lý mùa vụ, cửa sổ 13 tuần trên sales đã bỏ cờ False và policy bốn tuần riêng. Không gọi Benchmark là Order-up-to ba tuần của đồ án.

## 7. LightGBM và CatBoost thực sự học gì?

Hai mô hình là cây tăng cường gradient: nhiều cây nhỏ được cộng dần để giảm lỗi. Với horizon h, có thể trình bày `F_h(x) = Σ η·f_m,h(x)`, trong đó x là feature đã biết, f_m,h là cây thứ m cho horizon h và η là learning rate. Đây là mô tả họ thuật toán; không cần tự cài lại thuật toán tối ưu của thư viện.

LightGBM phù hợp dữ liệu bảng và khai báo categorical theo vocabulary training. CatBoost nhận cột categorical dưới dạng chuỗi và `cat_features`. Vocabulary chỉ fit trên train; mã chưa thấy được ánh xạ theo schema, không học từ actual của validation. Không khẳng định mã đã bật mọi kỹ thuật trong bài báo gốc hoặc đã chọn Ordered boosting nếu constructor không đặt tham số đó.

Học global nghĩa là nhiều cặp Store–Product cùng góp hàng training. ID/hierarchy và feature cho phép mô hình phân biệt các chuỗi. Direct multi-horizon nghĩa là ba estimator riêng; không lấy H1 rồi đệ quy ba lần như một mô hình autoregressive.

`scripts/train_models.py` đã tuning hai trials mỗi family trên hai origins trong 117 tuần đầu. Dùng tối đa 80 cây, early stopping patience 10 và inner holdout tám target-weeks; sau khi chọn số cây thì refit trên toàn dữ liệu hợp lệ đến cutoff. Tham số được tái sử dụng giữa ablations, không tối ưu riêng mọi biến thể. Ngân sách đó kiểm chứng pipeline, không chứng minh HPO hội tụ.

Ba lớp mục tiêu cần phân biệt: point LightGBM fit với regression L2, CatBoost fit với loss RMSE; study chọn params bằng MAE trung bình; bước tồn kho đánh giá cost EUR và fill rate. Không nói model được huấn luyện trực tiếp để tối thiểu hóa chi phí tồn kho.

Vì sao chỉ hai họ ML? Chúng đáp ứng dữ liệu bảng/categorical, đã có bundles và kiểm thử, đủ tạo đối chiếu với baseline trong phạm vi đồ án. Thêm LSTM/Transformer không tự làm câu hỏi nghiên cứu tốt hơn và không thuộc phạm vi chốt.

## 8. Các thước đo

Đặt `e_i = ŷ_i − y_i`. MAE = trung bình `|e_i|`; RMSE = căn trung bình `e_i²`; WAPE = `Σ|e_i| / Σ|y_i|`; Bias = trung bình `e_i`. MAE/RMSE/Bias có đơn vị hàng; WAPE là tỷ lệ. Bias dương thiên cao, âm thiên thấp. WAPE mẫu số 0 là chưa xác định, không phải 0%.

Chi phí mô phỏng = holding + shortage. Fill Rate = tổng lượng phục vụ / tổng demand, không trung bình tỷ lệ từng SKU. `average_inventory` trong bảng experiment là trung bình tồn cuối trên cặp–tuần thuộc phạm vi chấm điểm; không phải tổng tồn tại một snapshot trên website.

MAE pooled của Official Test dùng sáu origins × ba horizon. Dashboard So sánh còn cắt target vào score window 3–8, vì vậy hai MAE không buộc bằng nhau. Historical OOF lại là nguồn khác. Khi trả lời phải nói nguồn, tập hàng và đơn vị trước khi so số.

## 9. Từ dự báo sang đơn

Với Order-up-to coverage 3: `S = ŷ_H1 + ŷ_H2 + ŷ_H3`, `IP = I + P`, `Q = ceil(max(S − IP, 0))`. I là tồn đã có, P là toàn bộ hàng đang về. Forecast chưa làm tròn; Q là số nguyên không âm. Không thay IP bằng tồn dự kiến trong công thức này.

**Ví dụ minh họa công thức, không phải kết quả dataset:** forecast 20/25/30, on-hand 30 và pipeline 10 thì target 75, IP 40, Q 35. Ví dụ không được dùng thay file VN2 thiếu.

Lead time 2 nghĩa đặt đầu Week k, nhận đầu k+2. Origin là cuối k−1, nên tuần nhận tương ứng H3. Week 1–6 ra đơn, Week 7–8 không đặt mới. Mỗi tuần nhận hàng đến hạn, phục vụ min(tồn đầu, demand), ghi lost sales rồi tính tồn cuối. Không cộng lost sales cũ vào nhu cầu tuần sau. Holding 0,2 EUR/đơn vị tồn cuối, shortage 1 EUR/đơn vị mất bán; chỉ Week 3–8 vào điểm chính thức.

## 10. Nói trung thực khi ML không thắng

Croston có thể ổn định hơn một mô hình nhiều tham số trên dữ liệu gián đoạn, nhất là khi tuning ít và thiếu biến ngoại sinh. Đây là giải thích có thể phù hợp, không phải bằng chứng nhân quả. Hãy dùng bảng đã lưu để nói phương pháp nào rẻ hơn, fill rate nào thấp hơn và mẫu đánh giá ngắn bao nhiêu; không chọn lại tham số bằng test.

Đóng góp ở đây là pipeline được kiểm chứng và hệ thống giải thích quyết định, không phải phát minh hai thuật toán hoặc chứng minh ML luôn vượt baseline. Tài liệu nguồn thuật toán đã xác minh nằm ở bibliography của bản thảo; thông số/behavior của implementation phải đối chiếu source và model metadata.
