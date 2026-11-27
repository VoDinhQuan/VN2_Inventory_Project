# Thiết kế nghiên cứu đề xuất

## Câu hỏi và giả thuyết

RQ1: Xử lý stockout có cải thiện dự báo và chi phí so với raw sales? RQ2: Global ML H1–H3 có vượt baseline trên cùng fold? RQ3: Sai số thấp có đồng nghĩa chi phí thấp? RQ4: Tối ưu policy theo chi phí tạo thêm lợi ích bao nhiêu? Đây là câu hỏi nghiên cứu, chưa có kết luận thực nghiệm.

Đơn vị: Store–Product–tuần. Đích dự báo chính có thể quan sát là doanh số; cầu tiềm ẩn chỉ là ước lượng được đánh dấu. Trong mô phỏng chính thức, doanh số CSV được coi là nhu cầu đầu vào; sales thực hiện bởi simulator có thể thấp hơn. Không dùng chính kết quả imputation làm ground truth để tự khẳng định độ chính xác.

## Giao thức thời gian

Chỉ Week 0 sales (12/04/2021–08/04/2024) được dùng thiết kế/chọn mô hình. Dự kiến expanding-window với tối thiểu 104 tuần train, các origin cách nhau 8 tuần và cửa sổ mô phỏng 8 tuần không chồng lấn nếu dữ liệu cho phép. Chốt origin cụ thể sau Phase 1 trước khi xem kết quả. Trong mỗi origin, fit chỉ trên train; chọn tham số bằng các origin validation, dành block lịch sử cuối để đánh giá lựa chọn. Không đưa target sau cutoff vào fit; với direct horizon h, chỉ giữ hàng có target đã quan sát trước cutoff fit.

Mỗi vòng đặt trước tuần k chỉ được thấy dữ liệu đến k−1. H1/H2/H3 tính từ tuần cuối biết doanh số; đơn đặt trước k đến đầu k+2 tương ứng H3. Initial state lịch sử chưa có snapshot thật: phải định nghĩa warm-up/trạng thái chung cho mọi mô hình, ghi rõ giả định và kiểm tra độ nhạy; không gọi đây là lịch sử tồn kho thật.

Official test 1–8 tách biệt. Phase 2 chỉ tái lập benchmark cố định và đối chiếu simulator; không tìm coverage tốt hơn trên test. Phase 8 lưu cấu hình, model hash, cutoff, seed trước final test. Sau xem test, thay đổi nào cũng phải ghi là phân tích hậu kiểm, không tuyên bố test độc lập. Tránh sử dụng gợi ý tham số hậu kiểm trên website như bằng chứng chọn tham số.

## Ma trận thực nghiệm

- Giữ policy cố định để so mô hình; giữ mô hình cố định để so policy.
- Raw sales / mask hoặc downweight / imputation chỉ bằng quá khứ; giữ nguyên cột gốc và cờ ước lượng.
- Features cơ bản / thêm stockout quá khứ / thêm hierarchy / scaling; phân nhóm phải fit trong fold.
- Policy mặc định / policy tối ưu validation; thử lead time, holding, shortage riêng dưới nhãn what-if.
- Khi không nhận cờ stock mới: coi là chưa biết, thêm missing indicator hoặc chạy phương án không cờ mới; không suy ra cờ thật từ tồn kho mô phỏng. So sánh với giao thức chính thức cung cấp cờ quá khứ như một kịch bản riêng.

Các baseline Naive, MA, Seasonal Naive, Croston/SBA và global LightGBM/CatBoost dùng cùng origin, horizon, target, trạng thái ban đầu và ngân sách tìm tham số được ghi lại. Quantile là mở rộng; critical ratio 1/(1+0,2) chỉ là tham chiếu một kỳ, không khẳng định tối ưu nhiều kỳ.

## Đánh giá

Forecast: MAE, RMSE, WAPE=Σ|y−f|/Σ|y|, bias=mean(f−y); MASE với scale naive trên train hợp lệ. Pinball/coverage chỉ cho quantile. Khi mẫu số 0: trả NA có lý do, không thay bằng 0 tùy tiện. Báo cáo theo horizon, tổng thể và nhóm chuỗi.

Inventory: holding, shortage, total cost, lost sales, fill rate=served/demand, tỷ lệ SKU-tuần lost>0, average ending inventory, lượng đặt. Tổng chi phí chính thức chỉ tuần 3–8; tuần 1–2 là setup. Báo cáo phạm vi tuần của từng KPI. Cost reduction=(benchmark−candidate)/benchmark trên cùng phạm vi; mẫu số không hợp lệ trả NA.

So sánh cặp theo origin; kiểm tra tương quan forecast error–cost và mức phân tán, không suy diễn quan hệ nhân quả từ tương quan. Nếu ít origin, báo cáo mô tả và hạn chế, không khẳng định ý nghĩa thống kê. Mọi bảng luận văn phải trỏ tới run/result cụ thể.

## Giới hạn đã biết

Một nhà bán lẻ ẩn danh; cờ có thể sai; không biết cầu mất thật; không có giá trị hàng hóa; lịch sử tồn kho chỉ có initial state chính thức. Mẫu báo cáo trường chưa có, cấu trúc học thuật hiện tại là đề xuất. Winner report là technical report trên arXiv, chưa xác nhận phản biện khoa học.
