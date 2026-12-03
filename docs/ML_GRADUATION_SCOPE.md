# Phạm vi Machine Learning chính — Graduation Final

Ngày 03/12/2026. Tên đề tài làm việc theo yêu cầu sinh viên: **ỨNG DỤNG HỌC MÁY TRONG DỰ BÁO NHU CẦU VÀ TỐI ƯU HÓA CHÍNH SÁCH HÀNG TỒN KHO NGÀNH BÁN LẺ: NGHIÊN CỨU THỰC NGHIỆM TRÊN BỘ DỮ LIỆU VN2**. Chưa xác nhận tên chính thức với trường.

## 1. Phạm vi chốt
- Một dataset VN2; 157 tuần lịch sử, 8 tuần test; 67 cửa hàng, 297 sản phẩm, 599 cặp thực, 94.043 quan sát lịch sử.
- Hai họ ML: LightGBM, CatBoost. Ba đối chứng: Official Benchmark, MA26 và Croston. Dự báo trực tiếp H1–H3, dùng kết quả V1 đã lưu.
- Chính sách chính Order-up-to; Benchmark dùng chính sách chính thức riêng. Mục tiêu chi phí theo VN2 và phân tích đánh đổi mức phục vụ, không tuyên bố tối ưu đồng thời hai mục tiêu.
- Giữ 6 trang, 3 bộ lọc, biểu đồ, trace và xuất CSV; 16 cấu hình, SHAP, quantile, phân nhóm và What-if vẫn có trong mục nâng cao/Enterprise. Không sửa backend, không train/tune/replay test, không thêm thuật toán.
- Đây là **thu gọn phạm vi sử dụng và trình bày**, không phải mô hình mới hay rút gọn feature thực tế. 5 đại diện đã có sẵn trong dashboard/services/graduation.py trước thay đổi.

| ID | Phương pháp | Policy | Vai trò |
|---|---|---|---|
| EXP01 | Official Benchmark | official | Mốc chính thức |
| EXP02 | MA26 | order_up_to | Đối chứng đơn giản |
| EXP03 | Croston | order_up_to | Đối chứng nhu cầu gián đoạn |
| EXP06S | LightGBM mask + scaling | order_up_to | Đại diện ML |
| EXP05S | CatBoost raw + scaling | order_up_to | Đại diện ML |

Không chọn lại mô hình hoặc tham số bằng Official Test; đây là nhóm trình bày đã có từ Graduation Edition. CatBoost mask + scaling dùng khi mô tả kết quả lịch sử (EXP05MS ở test), không nhầm với EXP05S.

## 2. Đọc code theo một luồng
| Bước | File cần đọc | Ý chính cần hiểu |
|---|---|---|
| Dữ liệu | src/preprocessing.py, src/stockout_handler.py | Cờ stockout, raw/mask, sales khác latent demand |
| Đặc trưng | src/forecasting.py, src/feature_pipeline.py | Lag, rolling 4/13/26, lịch, scaling 53 tuần |
| Mô hình | src/models/lightgbm_model.py, src/models/catboost_model.py | Gradient boosting trên bảng, biến phân loại |
| Huấn luyện | scripts/train_models.py, src/model_training.py | Fit theo cutoff, temporal early stopping, direct H1–H3 |
| Mô phỏng | configs/experiments/final.yaml, src/policies/, docs/EXPERIMENT_RESULTS.md | 3 tuần coverage, lead time 2, lost sales |
| Phần mềm | dashboard/graduation_app.py, dashboard/services/graduation.py, dashboard/graduation/views.py | Đọc SQLite/kết quả đã lưu, không train khi lọc |
 
Lịch sử chia 117/40 tuần; 38 origins OOF, ML refit mỗi 12 origins; tuning 2 trials/family trên 2 origins trong 117 tuần đầu. Final weights fit trên lịch sử 157 tuần và cố định trong test. Không mô tả thành chia ngẫu nhiên hoặc huấn luyện hằng tuần. Các knobs legacy có phần hardcode; không chỉnh YAML để tuyên bố đã retrain.

## 3. Bảng kết quả chính dùng trong báo cáo

Nguồn: [EXPERIMENT_RESULTS.md](EXPERIMENT_RESULTS.md), bảng mục 4, run 20261127T195727_7863611b. MAE pooled: 6 origins × H1–H3; cost/fill: score weeks 3–8. **Không dùng bảng này để khẳng định MAE giao score window trên dashboard phải giống tuyệt đối**; trang So sánh lọc target vào score window. Bảng mô tả hậu nghiệm, không phải selection trên test.

| Cấu hình | MAE (đơn vị) | Chi phí EUR | Fill rate % |
|---|---:|---:|---:|
| EXP01 | 1.6540 | 4334.0 | 89.7490 |
| EXP02 | 1.8202 | 4085.4 | 84.4332 |
| EXP03 | 1.7324 | 4012.4 | 80.2872 |
| EXP06S | 1.7418 | 4065.0 | 78.2712 |
| EXP05S | 1.6968 | 4290.0 | 73.6497 |

LightGBM giảm 269 EUR (6.2067%) so với Benchmark, nhưng giảm 11.4777 điểm phần trăm fill khi tính từ giá trị chưa làm tròn. Croston rẻ hơn LightGBM 52.6 EUR và fill cao hơn trong test này; Benchmark có pooled MAE thấp nhất và fill cao nhất trong 5 đại diện. Không gọi ML luôn thắng hoặc phương pháp rẻ nhất là khuyến nghị triển khai thực tế. So sánh Benchmark gồm khác biệt cả forecast và policy.

Scaling của LightGBM mask: EXP06 4853.6 EUR → EXP06S 4065.0 EUR, giảm 788.6 EUR trong phép ablation đã chạy; không chứng minh scaling luôn tốt hơn. Lịch sử: CatBoost mask + scale MAE 2.0189 so SBA 2.0355 (khoảng 0.81%); không tuyên bố ý nghĩa thống kê.

## 4. Công thức nghiệp vụ dễ bảo vệ
Với các cấu hình Order-up-to coverage 3: target = H1 + H2 + H3; inventory position = on-hand + toàn bộ pipeline; Q = ceil(max(target − inventory position, 0)). Đặt hàng tuần 1–6, lead time 2, tuần 7–8 không đặt. Official Benchmark và các policy khác có quy tắc riêng. Minh họa giả định H1=20,H2=25,H3=30,on-hand=30,pipeline=10 → Q=35; đây không phải số thực nghiệm. Tổng chi phí chấm điểm = tổng (0.2 × tồn cuối + 1 × lost sales) tuần 3–8. Fill rate = tổng served / tổng demand mô phỏng.

## 5. Hạn chế phải giữ trong báo cáo
Sales quan sát không xác định latent demand; dữ liệu ít biến ngoại sinh; test 8 tuần, score 6 tuần; ngân sách tuning nhỏ; prior exposure/aborted run đã công khai; không có unseen external test; không có minimum fill constraint; model artifacts/database không đầy đủ trong bare clone. Xem [KNOWN_LIMITATIONS.md](KNOWN_LIMITATIONS.md). Không dùng điểm QA lịch sử để tuyên bố đã kiểm thử lại nhánh mới.

## 6. Nghiệm thu sáu chức năng
Giữ nguyên [hướng dẫn Retail Analytics](RETAIL_ANALYTICS_GUIDE.md). Chạy app từ launcher. Kiểm tra 6 trang, giữ 3 filters, forecast H1–H3, 5/16 cấu hình, trace order và CSV đủ template 599 cặp. Chạy tests/test_graduation_edition.py với bộ assets hợp lệ; không tự tạo dữ liệu thay thế. Kiểm tra trực quan bằng trình duyệt và đối chiếu với máy người dùng. Các bước runtime còn cần thực thi trên máy có tài sản.

Bản nghiên cứu đầy đủ: [THESIS_FULL.md](../reports/thesis/THESIS_FULL.md). Bản trình bày gọn độc lập: [GRADUATION_REPORT_DRAFT.md](../reports/thesis/GRADUATION_REPORT_DRAFT.md). Không ghi đè template/render/bằng chứng Phase12.

## 7. Bản hoàn thiện đã kiểm chứng

Tài liệu phạm vi ban đầu được giữ từ commit người dùng `a010896b`; chỉ sửa chênh lệch fill làm tròn ở trên và bổ sung các chỉ dẫn hiện hành. Lượt mới kiểm metadata của toàn bộ bundles, tái tạo forecast bằng trọng số đã lưu, đối chiếu OOF/SQL/Order-up-to và giữ nguyên byte website/launcher. Không giảm feature hoặc thay trọng số để làm mô hình dễ trình bày hơn.

Đường đọc mới: [giải thích ML cho sinh viên](ML_EXPLANATION_FOR_STUDENT.md), [kiến trúc giản lược](SIMPLIFIED_ARCHITECTURE.md), [hướng dẫn bảo vệ](GRADUATION_DEFENSE_GUIDE.md). [QA hiện tại](../reports/graduation_final/QA_REPORT.md) chứa lần chạy mới; không dùng XML lịch sử như thể đã kiểm lại. Bản thảo rút gọn có riêng bảng historical, Official pooled và dashboard score window. CatBoost mask + scaling trong ví dụ historical nâng cao không được đổi tên thành EXP05S raw + scaling.

Giữ 16 cấu hình và các entry nghiên cứu để truy xuất. Không refactor production code trong lượt này vì chưa có lợi ích đủ lớn để bù rủi ro import/serialization; phần đơn giản hóa nằm ở luồng học, entry kiểm chứng chỉ đọc và tài liệu.
