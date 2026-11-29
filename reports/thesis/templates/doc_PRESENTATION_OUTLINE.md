# Dàn ý slide bảo vệ — dự kiến15 phút

Chưa có quy định trường; đề xuất12 slide chính, appendices dự phòng. Không phải deck đã dựng/PPTX hay bản đã rehearsal. Dùng cùng số liệu đã render từ artifacts, không chép số khác vào biểu đồ thủ công.

| Slide | Nội dung và thông điệp | Minh họa từ báo cáo | Thời gian dự kiến |
|---|---|---|---:|
| 1 | Tên đề tài, thông tin cá nhân chưa cung cấp; đặt câu hỏi dự báo→quyết định | Frontmatter, không tự điền trường/GVHD | 0:40 |
| 2 | Mục tiêu, RQ và phạm vi VN2 | Bảng 1.1 | 1:00 |
| 3 | Dữ liệu, zero/flags, mức độ gián đoạn | Hình 3.1/3.4 và {{hist.pairs}} cặp | 1:10 |
| 4 | Framework và anti-leakage | Origin→H1–H3, target cutoff, pipeline | 1:20 |
| 5 | Baselines/ML/scaling/masking | Bảng 4.1–4.2; chỉ method đã chạy | 1:20 |
| 6 | Simulator/lead time/policies | Công thức 4.2–4.4, đặt W1 nhận W3 | 1:20 |
| 7 | Historical forecast results | Bảng 6.1–6.3, MAE vs RMSE | 1:15 |
| 8 | Official cost–service | Bảng 6.5/Hình 6.4, Croston {{EXP03.score}} EUR và fill giảm | 1:40 |
| 9 | Ablation/sensitivity/limitations | Bảng 6.8/Hình 6.6, không global optimum | 1:15 |
| 10 | Hệ thống/demo ngắn | Kiến trúc5.1, orders/whatif/thật | 1:30 |
| 11 | QA/reproducibility/provenance | {{qa.tests}} tests, clean retrain, diff 0; prior exposure | 1:10 |
| 12 | Trả lời RQ, đóng góp/hướng tiếp | Bảng 7.1; không novelty/SLA claim | 1:20 |

Tổng phân bổ 15:00. Đây là time budget, không số đo đã luyện tập. Mỗi slide có chỉ dẫn bảng/hình/artifact ở footer; bảng cost phải ghi Week 3–8/EUR, fill%, forecast MAE phải ghi scope. Khi đổi thứ tự hình trên slide, giữ nhãn nguồn luận văn để truy vết.

Appendices: Data Dictionary; schema/ERD; manual oracle; full16 experiments; weekly costs; quantile calibration; frozen manifest; technical rerun disclosure; known limitations; command setup/QA. Bibliography ở cuối đủ các nguồn thực sự dẫn trên slide, APA7 tạm thời.

Không dùng slide “ML tốt nhất” nếu thiếu tên metric/scope. Không gọi mức giảm cost là tăng lợi nhuận. Không show Monte Carlo/ERP/đăng nhập như đã triển khai. Để1 slide backup về vì sao CatBoost MAE tốt nhưng inventory không tốt nhất.
