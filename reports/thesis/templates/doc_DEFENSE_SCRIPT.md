# Kịch bản thuyết trình — ngân sách khoảng 15 phút

Bản chuẩn bị ngày 29/11/2026. Tên trường, người trình bày và giảng viên hướng dẫn chưa cung cấp. Phân bổ dưới đây tổng15 phút, có thao tác minh họa và dừng nhìn hình; **chưa đo thời gian nói thật**. Cần tập với đồng hồ, không gọi số phút dự kiến là kết quả kiểm thử. Những đoạn trong ngoặc vuông là chỉ dẫn, không đọc nguyên văn.

## 00:00–00:40 — Mở đầu

Kính thưa hội đồng, em xin trình bày đề tài xây dựng hệ thống hỗ trợ quyết định quản lý tồn kho bán lẻ dựa trên dự báo đa chân trời, nghiên cứu trên dữ liệu VN2. Câu hỏi em bắt đầu không chỉ là dự báo tuần tới bán bao nhiêu, mà là: từ dự báo đó, nên đặt bao nhiêu hàng khi hàng về chậm và mất bán hàng có chi phí khác giữ tồn?

Đồ án kết hợp thực nghiệm dự báo, mô phỏng tồn kho và phần mềm tra cứu quyết định. Em sẽ trình bày cả kết quả cải thiện và những trường hợp không đạt kỳ vọng, cùng giới hạn của bằng chứng hiện có.

## 00:40–01:40 — Vấn đề và câu hỏi nghiên cứu

Trong bán lẻ, tồn quá nhiều làm tăng chi phí; tồn quá ít làm mất khả năng phục vụ. Sales quan sát cũng có thể bị giới hạn khi hết hàng, nên không tự đồng nhất với nhu cầu thật. Khi lead time dài hơn một tuần, chỉ biết dự báo tuần gần nhất là chưa đủ: cần xét nhu cầu trước lúc đơn mới đến và các đơn đang về.

Em đặt năm câu hỏi. Dữ liệu có những đặc điểm nào ảnh hưởng cách làm? Global ML có cải thiện so baseline không? Masking và scaling có luôn hữu ích không? Accuracy tốt hơn có bảo đảm cost và service tốt hơn không? Cuối cùng, hệ thống có truy vết và tái lập được trong phạm vi đồ án không? Mỗi câu hỏi được nối với bảng kiểm và kết luận ở cuối báo cáo. Đây là đánh giá trên VN2, không phải khảo sát toàn ngành hay doanh nghiệp Việt Nam.

## 01:40–02:50 — Dữ liệu và giới hạn quan sát

Dữ liệu có {{hist.stores}} cửa hàng,{{hist.products}} sản phẩm và {{hist.pairs}} cặp thực tế, lịch sử {{hist.weeks}} tuần. Em giữ các cặp thật thay vì tạo mọi tổ hợp. Các file Week 1–8 là snapshot tích lũy nên không được nối dọc tùy tiện.

[Chỉ biểu đồ zero–flags.] Tỷ lệ sales bằng 0 là {{hist.zero_pct}}%, trong khi cờ False là {{hist.false_pct}}%. Đặc biệt có {{hist.zero_true}} quan sát zero nhưng vẫn True. Điều đó giải thích vì sao không thể sửa mọi số0 thành nhu cầu bị mất. Cờ chỉ nói về cuối tuần và có thể sai; em không biết chắc lượng cầu tiềm ẩn. Data Audit không thấy missing gốc trong bộ hiện tại, nhưng các contract và test vẫn phân biệt missing với zero. Những đỉnh lớn được giữ vì chưa có nhãn chứng minh lỗi nhập.

## 02:50–04:10 — Framework và chống leakage

Quy trình gồm dữ liệu, preprocessing/feature, forecast, policy, simulator và evaluation. Forecast origin là tuần đã hoàn tất; H1, H2, H3 là ba tuần đích sau origin. Một training row chỉ được dùng khi tuần target không vượt fit cutoff. Input model không chứa target metadata. Flag và scaler cũng phải cắt theo thông tin đã biết, không chỉ riêng sales.

Em dùng117 tuần đầu cho initial training và40 tuần đích cuối cho validation. Có 38 origins chung để cả ba horizons còn nằm trong lịch sử. Tuning của ML ở bên trong phần đầu; early stopping dùng phần cuối nội bộ train, không dùng nhãn outer validation. Kiểm thử thay dữ liệu sau cutoff rồi so đầu vào trước cutoff giúp phát hiện những cách nhìn tương lai vô tình. Đây là bằng chứng kiểm thử trong các tình huống cụ thể, không phải chứng minh hình thức cho mọi dữ liệu.

## 04:10–05:30 — Các phương pháp đã triển khai

Baselines gồm naive, các moving averages, seasonal naive, Croston, SBA và level smoothing. Croston hữu ích để đối chứng vì tách lượng dương và khoảng giữa các lần dương; nó cũng có hạn chế khi sản phẩm không bán trong thời gian dài.

Em huấn luyện global LightGBM và CatBoost riêng cho mỗi horizon. Mỗi family có raw/mask và có/không scaling. Raw giữ doanh số quan sát nhưng vẫn có historical stockout features, nên không gọi raw là xóa toàn bộ thông tin stockout. Scaling dùng mức trailing riêng chuỗi để giảm chênh lệch quy mô. Quantile LightGBM dùng pinball loss và hậu xử lý crossing đã khóa.

Budget chỉ hai trials mỗi family nên đây là pilot có kiểm soát, chưa phải tuning sâu. Weighting và historical imputation có code/tests nhưng chưa có bảng thực nghiệm tương đương các phương pháp chính. Monte Carlo chưa triển khai; em không trình bày nó như một kết quả đã làm.

## 05:30–06:50 — Simulator và quyết định

[Chỉ timeline đơn Week 1→nhận Week 3.] Trong VN2, đơn đầu tuần k về đầu k+2. Mỗi tuần simulator nhận receipts đến hạn, phục vụ tối đa lượng available, ghi phần không phục vụ là lost sales, rồi tính ending inventory. Lost sales không trở thành backorder tuần sau.

Chi phí canonical là 0,2 EUR cho một đơn vị tồn cuối tuần và1 EUR cho một đơn vị mất bán; transit không tính holding. Đặt tuần 1–6, score tuần 3–8. Week 1–2 setup được báo riêng vì đơn mới chưa tác động.

Các policy dùng inventory position hoặc tồn dự phóng trước đơn mới đến. Projection xét nhu cầu trong lead time và receipts đúng tuần; không giữ tồn âm để giả thành backlog. Đơn riêng là ceil của phần thiếu giữa target và base, chặn dưới0. Grid hữu hạn chọn tham số trên historical tuning; không gọi là tối ưu toàn cục. Simulator riêng được so với official trên cùng bộ đơn để tránh một policy tốt chỉ vì sai quy tắc mô phỏng.

## 06:50–08:05 — Kết quả dự báo lịch sử

[Chỉ bảng6.1.] CatBoost mask có scaling đạt MAE {{catboost_mask_scale1.MAE}} so với SBA {{sba.MAE}} đơn vị. Tuy nhiên seasonal naive có hành vi khác theo RMSE, và nhiều baseline vẫn cạnh tranh với ML. Em không kết luận một model thắng mọi metric hay mọi nhóm nhu cầu.

Các hàng OOF có target chồng lấn giữa origins/horizons, nên không coi tất cả như những quan sát thống kê độc lập. Calibration cũng chưa hoàn hảo: quantile0,9 không tự bằng fill rate90%. SHAP trong báo cáo là global importance của rolling OOF H1 sample, không giải thích nhân quả hay final weights của mọi SKU. Phần phân tích lỗi giữ nguyên các trường hợp sai lớn, không bỏ chúng để tăng điểm.

## 08:05–09:45 — Kết quả tồn kho và trade-off

[Chỉ hai cột cost/holding/shortage và fill.] Benchmark tái lập là {{EXP01.score}} EUR. Trong16 experiments đã khóa, Croston+order-up-to có cost {{EXP03.score}} EUR, giảm {{EXP03.cost_reduction}}%. ML tốt nhất trong tập là LightGBM mask+scale với {{EXP06S.score}} EUR, chưa vượt Croston.

Điểm quan trọng là trade-off: fill ratebenchmark {{EXP01.fill_rate}}%, còn Croston {{EXP03.fill_rate}}%, giảm {{delta.fill}} điểm phần trăm. Holding giảm nhưng shortage tăng. Vì vậy em không trình bày giảm cost như thắng đồng thời về service hoặc tăng lợi nhuận thực. Nếu doanh nghiệp bắt buộc một mức phục vụ tối thiểu, phải chốt bài toán chọn policy có ràng buộc đó trước khi đánh giá.

Benchmark có accuracy pooled tốt nhưng cost không thấp nhất. Forecastsupport H1/H2/H3 cũng không trùng hoàn toàn score window. Kết luận phù hợp là quyết định còn phụ thuộc trạng thái, timing và cấu trúc chi phí, không chỉ độ lớn sai số dự báo.

## 09:45–11:00 — Ablation và sensitivity

Các đối chứng giữ cùng family hoặc preprocessing/policy theo cấu hình đã khóa. Scaling hữu ích trong một số biến thể, còn masking không mang lợi ích nhất quán. Safety factor được validation chọn 0 nên EXP07 trùng EXP06; em giữ kết quả thật thay vì đổi tham số để có một dòng khác.

EXP08 là hybrid masked point và raw quantile, không một quantile model mới. Scenario không nhận flags mới được tách rõ. Sensitivity cost chỉ tái tính trên quyết định đã khóa; lead time what-if chạy historical với warm-up riêng. Không dùng các kết quả này để quay lại chỉnh Official Test. Những thay đổi tỉ lệ phạt thiếu/giữ cho thấy thứ hạng có thể phụ thuộc cost assumption, nên cần thận trọng khuyến nghị vận hành.

## 11:00–12:30 — Hệ thống và minh họa ngắn

[Mở Overview rồi Orders của một cặp/origin thực; không đi hết12 trang.] Phần mềm dùng SQLite để truy vấn các observations và artifacts có run/model/policy context. Streamlit đọc qua services có cache, không train lại mỗi lần lọc. Trên trang orders có on-hand, pipeline, forecast, target, base và số lượng đề xuất; người dùng xem được công thức số học.

[Chỉ What-if hoặc ảnh đã lưu nếu thiếu thời gian.] Kịch bản What-if là historical MA26 và được gắn nhãn giả định, không thay score official. CSV export giữ đủ template dù đang xem một SKU. Dữ liệu tồn kho mô phỏng không được hiển thị như kho thật thời gian thực. Hệ thống không có đăng nhập/ERP hoặc gửi đơn thật; thiếu artifacts thì báo lỗi, không random data.

## 12:30–13:40 — Kiểm chứng và giới hạn độc lập

Phase 11 có {{qa.tests}} tests đạt trong venv dự án và venv mới; real server có {{qa.smoke}} interactions và 6 downloads. Các oracle inventory, lead timing, denominators, missing/emptystate và artifact errors được kiểm. Full historical retraining trong sandbox mới cho {{repro.baselines.rows}} baseline và {{repro.forecasting.rows}} ML predictions khớp bản gốc.

Tuy nhiên em không gọi test hoàn toàn chưa thấy. Benchmark/parity đã tiếp xúc dữ liệu, và có một aborted run do nhánh quantile thiếu flags trước lần hoàn chỉnh. Các mốc, cause, correction và hashes được giữ công khai, không đổi weights/hyperparameters để ép kết quả. Tái lập đúng và test pass là bằng chứng kỹ thuật, không chứng minh superiority thống kê hoặc production readiness.

## 13:40–15:00 — Kết luận và hướng phát triển

Em trả lời các RQ như sau: dữ liệu có gián đoạn và giới hạn quan sát nên cần phân biệt zero, missing và stockout; một số ML cải thiện accuracy theo metric nhưng không thắng mọi baseline; masking/scaling không có lợi ích đồng nhất; cost và service có đánh đổi; hệ thống tái lập và hoạt động trong phạm vi đã kiểm, vẫn còn các giới hạn rõ ràng.

Đóng góp của đồ án là tích hợp quy trình có truy vết từ dữ liệu tới quyết định, simulator có parity, thực nghiệm có đối chứng và DSS trình bày đúng scope. Em không nhận thuật toán tham khảo là phát minh, không khẳng định global optimum hay khôi phục true lost demand.

Hướng tiếp là xử lý các contract legacy có version, thêm dữ liệu kiểm định mới, uncertainty/calibration và service constraints theo protocol chốt trước. Với triển khai thực cần phỏng vấn người dùng, dữ liệu chi phí, security và load testing. Em xin cảm ơn hội đồng và sẵn sàng trình bày source, bằng chứng hoặc giới hạn của từng kết luận.
