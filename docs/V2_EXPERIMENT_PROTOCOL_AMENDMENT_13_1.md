# V2 protocol amendment 13.1 — Làm rõ chronology và support

Phiên bản 13.1-A1, lập trước mọi thực nghiệm V2. Tài liệu gốc `V2_EXPERIMENT_PROTOCOL.md` giữ nguyên bytes để truy xuất lịch sử. Amendment này làm rõ thiết kế, không phải kết quả forecast/inventory và không phê duyệt training. Bằng chứng arithmetic được sinh bởi `audit_tools.phase13_1.protocol.verify_protocol`; không dùng Official demand.

## 1. Forecast support khác demand evaluation support

Historical index 0..156 có 157 tuần. Initial training 0..116 có 117 tuần. Forecast origins 116..153 có 38 origins. Mỗi Store–Product có H1/H2/H3 tại cùng origins, tổng 114 forecast rows; baseline và ML phải dùng đúng cùng khóa/origin/horizon/raw target. H1 đánh giá targets 117..154, H2 118..155, H3 119..156: mỗi horizon 38 targets, không được viết rằng từng horizon đều có đủ 40 validation targets. Support này là kết quả của việc giữ H1–H3 cân bằng và đủ nhãn, không loại SKU khó.

Inventory đánh giá demand indices 117..156, đủ 40 tuần. Đây là trục đánh giá quyết định liên tục khác trục metric forecast. Không lấy mean forecast error trên 38 origins gọi thành accuracy trên 40 tuần hoặc ngầm thêm origins 154..155 cho một số mô hình.

## 2. Timing đặt hàng và tail

Origin t nghĩa là tuần t đã kết thúc. Đặt đầu tuần t+1; lead time L=2 nhận đầu tuần t+3, ứng với target H3. Orders được ra ở indices 117..154, tức origins 116..153; đơn cuối 154 nhận ở 156. Tuần 155 và 156 không tạo đơn mới và không cần forecast origin mới để quyết định đặt. Chỉ cập nhật receipts, served sales, lost sales, holding và ending state trên demand đã reveal theo lịch. Không bỏ chi phí cuối kỳ hoặc reset pipeline.

O5 có 6 origins 148..153 nhưng demand window 149..156 có 8 tuần; đây là tail có chủ đích, không lỗi thiếu hai origins. H1/H2 dự báo trước đó vẫn có target thật để đánh giá theo đúng support; không backfill dự báo sau khi đã thấy actual.

## 3. State và nested selection

Warm-up MA13 chung 26 tuần indices 91..116, zero state ngay sau index 90 (trước tuần 91); giữ nguyên pipeline khởi tạo sau tuần 116 cho tất cả strategies. Warm-up decisions chỉ dùng lịch sử trước tuần ra quyết định. Warm-up cost báo riêng. Outer state của mỗi strategy chạy liên tục 117..156, không reset ở các biên 124/132/140/148. Cùng initial state không có nghĩa ép các policy có state giống nhau sau khi ra quyết định khác nhau.

Với c là block cutoff và b=c−20, HPO/model-choice cutoff ≤b; tuning origins b−24,b−16,b−8 và nhãn H1–H3 không vượt b. Inner policy demand b+1..c gồm 20 tuần; decision origins b..c−3 gồm 18, order weeks b+1..c−2, hai tuần cuối không đơn mới. Cadence inner model refit 8 tuần dự kiến có fit cutoffs b,b+8,b+16 khi đủ dữ liệu, luôn ≤origin; final outer weights fit đến c không được dùng backcast về b. Early stopping của mỗi fit cũng phải nằm bên trong fit cutoff, và phải test khi triển khai Phase15.

Model params chọn ở b, policy params chọn ở c bằng inner causal forecasts. Không chọn lại candidate grid/reference family/budget từ outer results. Ghi riêng selection cutoff, fit cutoff, policy cutoff, origin, target, flags availability; cache cần các khóa đó và checksum dữ liệu. Các ngưỡng/cadence vẫn cần serialize và khóa trước outer, không phải model đã fit.

## 4. Feasibility, scope và giới hạn

Constraint chỉ quyết định từ inner served/demand; với target phần trăm nguyên a, so `100*served >= a*demand` bằng số chưa làm tròn. Demand=0 cho fill rate N/A, không nhận là feasible nhờ phép nhân 0>=0 nếu contract không quy định riêng; ghi `undefined_service` và giữ trạng thái, không tự chọn policy để đạt mục tiêu giả. Không có candidate feasible thì giữ target và `no_feasible_candidate`, operational fallback được gắn nhãn đúng như protocol gốc. Outer service không được cam kết đạt chỉ vì inner feasible.

Forecast/grid/model comparison phải matched support và báo bất lợi. Không suy Q90 thành fill rate 90%, sorting quantiles thành calibration, hoặc finite grid thành global optimum. Historical và Official V1 đều đã được quan sát; V2 là retrospective walk-forward, không unseen external test. Không V2 training/Official replay trong Phase13.1. Những hợp đồng này cần implementation/negative-control tests ở Phase14–16; arithmetic audit không thay thế thực nghiệm.
