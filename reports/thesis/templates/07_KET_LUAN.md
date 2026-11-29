# Chương 7. Kết luận và hướng phát triển

## 7.1. Tóm tắt kết quả đạt được

Đồ án đã hiện thực một chuỗi xử lý từ dữ liệu tới quyết định và giao diện nghiên cứu, thay vì chỉ huấn luyện một bộ dự báo. Historical {{hist.weeks}} tuần được chuẩn hóa, giữ {{hist.pairs}} cặp thực tế, kiểm tra nguồn/miền/khóa và cắt thông tin theo thời gian. Baseline, global ML và quantile được so trên cùng forecast keys; policy và simulator xét pipeline/lost sales; SQLite lưu context và Streamlit hỗ trợ truy vấn/giải thích/What-if.

Trong tập Official Test đã khóa, Croston+order-up-to có cost {{EXP03.score}} EUR so benchmark {{EXP01.score}} EUR, nhưng fill rate thấp hơn {{delta.fill}} điểm phần trăm. ML tốt nhất của tập có cost {{EXP06S.score}} EUR, không vượt Croston. Kết quả này cho thấy đóng góp không nên được mô tả là “mô hình phức tạp luôn tốt hơn”, mà là khả năng đo và giải thích một đánh đổi bằng hệ thống có kiểm chứng.

## 7.2. Trả lời câu hỏi nghiên cứu

**Bảng 7.1. Câu hỏi–kết luận–bằng chứng–điều kiện áp dụng**

| RQ | Kết luận có bằng chứng | Nguồn và giới hạn |
|---|---|---|
| RQ1 | VN2 có nhiều zero và chuỗi gián đoạn, khác quy mô; zero khác missing/stockout. | Chương 3, EDA/cross-tab; clean source không làm latent demand quan sát được |
| RQ2 | Một số global ML cải thiện MAE so SBA: CatBoost mask+scale {{catboost_mask_scale1.MAE}} so {{sba.MAE}}. Không thắng mọi baseline/mọi metric. | Bảng 6.1–6.2; pilot HPO, cadence refit khác nhau, không significance claim |
| RQ3 | Không có lợi ích masking/scaling đồng nhất cho mọi family/scope; scaling hữu ích trong một số đối chứng, masking có thể làm cost xấu hơn. | Bảng 6.1/6.8; raw vẫn có stockout features; weight/imputation chưa có thí nghiệm tương đương |
| RQ4 | Accuracy, cost và service không cùng một mục tiêu; cost thấp hơn có thể fill rate thấp hơn. | Bảng 6.4–6.7, Hình 6.4; chi phí quy định VN2, không suy ra lợi nhuận thực |
| RQ5 | Canonical Windows pipeline có thể tái lập và DSS hoạt động trong các phép kiểm đã chạy; provenance/cutoff/parity có bằng chứng. | QA {{qa.tests}} tests, clean retrain, DB reconciliation và smoke; không production/bare clone/chứng nhận đa nền tảng |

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
