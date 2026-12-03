# Hướng dẫn chuẩn bị bảo vệ — Graduation Final

## 1. Thông điệp trung tâm

“Em xây dựng hệ thống dự báo lượng bán và hỗ trợ quyết định đặt hàng trên VN2. Em dùng LightGBM/CatBoost cạnh các đối chứng đơn giản, nối H1–H3 với Order-up-to, kiểm simulator và triển khai website giải thích quyết định. Kết quả cho thấy chi phí thấp hơn không luôn đi cùng mức phục vụ cao hơn.”

Đây là câu tóm tắt nội dung đã có, không phải cam kết ML luôn thắng hoặc phát minh thuật toán mới. Không gọi doanh số là doanh thu tiền, không gọi sales CSV là quan sát hoàn hảo của latent demand, không gọi dữ liệu mô phỏng là tồn kho thời gian thực.

## 2. Đường học tối thiểu

Đọc lần lượt [phạm vi](ML_GRADUATION_SCOPE.md), [giải thích ML](ML_EXPLANATION_FOR_STUDENT.md), [kiến trúc](SIMPLIFIED_ARCHITECTURE.md), Chương 3/5/6 của [bản thảo gọn](../reports/thesis/GRADUATION_REPORT_DRAFT.md) và QA mới. Mở từng file code được dẫn và tự lần một cặp Store–Product qua feature, forecast, inventory position rồi order.

Phải tự giải thích được: origin/target/cutoff; lag_1 mới nhất tại origin; raw khác mask; categorical khác numeric ID; scaling theo quá khứ; early stopping bên trong train; Q tính từ target và pipeline; lead time 2 tương ứng H3; khác metric scopes. Chưa hiểu phần nào thì luyện lại phần đó thay vì học thuộc tên thư viện.

## 3. Dàn ý dự kiến 15 phút

Đây là ngân sách đề xuất, **chưa đo rehearsal** và chưa phải quy định trường.

| Thời gian | Nội dung | Bằng chứng nên mở |
|---|---|---|
| 0:00–1:00 | Vấn đề chi phí và phục vụ; mục tiêu DSS | Tên đề tài, RQ |
| 1:00–2:30 | VN2, cặp thực, zero/stockout | Bảng dữ liệu và Data Dictionary |
| 2:30–4:30 | Feature groups, global/direct H1–H3, LightGBM/CatBoost | Sơ đồ pipeline |
| 4:30–6:00 | Temporal validation và chống leakage | Timeline, cutoff, early stopping |
| 6:00–8:30 | Kết quả năm đại diện; scope và trade-off | Bảng 5.1/5.3/5.4/5.6 |
| 8:30–11:30 | Demo website | Luồng sáu trang bên dưới |
| 11:30–13:30 | Tests, provenance, checksum; hạn chế | QA, manifest và known limitations |
| 13:30–15:00 | Trả lời RQ, đóng góp và việc chưa làm | Chương 7/checklist |

Nếu thời lượng trường khác, chỉnh số slide và phần demo sau khi được cung cấp quy định; không tự nói đã tuân thủ rubric chưa nhận.

## 4. Kịch bản demo ba phút

1. Mở bằng chuột `run_dashboard.bat`, dùng URL gốc rồi sidebar. Đừng mở cold deep link đã có giới hạn trong baseline.
2. **Tổng quan:** chỉ cấu hình đang xem, thời gian chấm điểm, cost/fill và đối chứng. Nói rõ saving âm nghĩa là tốn hơn; không chỉ trình bày chiều có lợi.
3. **Phân tích dữ liệu:** chỉ historical, giải thích zero khác missing/stockout và top sản phẩm theo đúng bộ lọc.
4. **Dự báo:** chọn một cặp, model/origin đã có, đọc H1–H3 và actual hậu kiểm. Nói metric dùng các hàng nào; không fit khi bấm bộ lọc.
5. **So sánh:** xem năm đại diện, chuyển tab đủ 16. Chỉ ô tốt nhất riêng từng tiêu chí, không gắn một nhãn Best Model chung.
6. **Tồn kho:** chọn snapshot, phân biệt on-hand/pipeline, chi phí tuần và cả khoảng biểu đồ. Thiếu forecast cuối không đổi thành 0.
7. **Đặt hàng:** bật chỉ cặp cần đặt, chọn dòng, giải thích target/base/rounding; tải CSV đủ 599 cặp. What-if/SHAP chỉ mở nếu được hỏi và còn thời gian.

Nếu live app không mở, có thể dùng ảnh/report làm fallback nhưng phải nói đây là ảnh chụp đã lưu. Không trình bày fallback như demo trực tiếp. Không chạy lại training hoặc Official Test để ứng biến trong buổi bảo vệ.

## 5. Hai mươi câu hỏi cần nắm

**1. Đề tài giải quyết bài toán gì?** Dùng dữ liệu tuần để dự báo lượng bán, chuyển dự báo thành lượng đặt có xét tồn/pipeline, rồi đánh giá chi phí và phục vụ. Website giúp người xem kiểm và giải thích quyết định, không gửi đơn thật.

**2. Vì sao dùng LightGBM và CatBoost?** Chúng phù hợp dữ liệu bảng, feature nhiều chuỗi và categorical; đã có trọng số/kết quả/kiểm thử. Đây là phạm vi đủ để so với baseline, không phải bằng chứng hai family là tốt nhất trên mọi dữ liệu.

**3. Global nghĩa là gì?** Nhiều chuỗi góp hàng vào cùng estimator của một horizon; ID/hierarchy và feature giúp phân biệt chuỗi. Không phải một model riêng cho mỗi SKU.

**4. Direct H1–H3 nghĩa là gì?** Ba estimator nhắm ba tuần đích từ cùng origin. Không lấy actual tương lai và không đệ quy H1 để tạo H2/H3.

**5. Vì sao lag_1 lại chứa tuần origin?** Origin là tuần cuối đã biết. Target ở origin+h nên sales origin hợp lệ; quy ước tên trong code đã ghi ở Feature Dictionary.

**6. Chia dữ liệu thế nào?** Initial 117 tuần, 40 tuần cuối historical validation; 38 origins chung để đủ nhãn H1–H3. Official Test tám tuần riêng. Không random split.

**7. Tuning có dùng test không?** Study đã có dùng hai origins trong initial training, hai trials mỗi family. Không dùng Official Test để chọn lại params trong lượt hoàn thiện. Prior test exposure từ các bước kỹ thuật trước vẫn phải công khai.

**8. Early stopping có leakage không?** Inner holdout chỉ nằm trong cutoff training; chọn số cây xong refit trên toàn nhãn hợp lệ đến cutoff. Kiểm cả target_week ≤ cutoff, không chỉ origin.

**9. Sales bằng 0 có phải hết hàng?** Không. Có zero với cờ còn hàng; cờ False cũng không cho lượng cầu mất. Masking là xử lý nghi ngờ censoring, không phục hồi true demand chính xác.

**10. Raw có bỏ hết thông tin stockout không?** Không. Raw dùng sales gốc cho effective series/target, nhưng có thể vẫn có stockout features đã biết. Không đánh tráo ý nghĩa tên biến thể.

**11. Scaling hoạt động ra sao?** Dùng mức lịch sử trailing của từng chuỗi tại origin; feature/target liên quan chia scale, output nhân lại. Không fit scale từ tương lai; scale cũng là một feature trong schema hiện có.

**12. Vì sao Croston có thể hơn ML?** Croston có ít tham số và tách kích thước/khoảng cách sự kiện dương. Với dữ liệu gián đoạn và tuning ML ít, nó có thể ổn định hơn. Đây là giải thích hợp lý, chưa phải kiểm chứng nhân quả.

**13. MAE trong báo cáo khác dashboard có sai không?** Chưa thể kết luận nếu scope khác. Official pooled có sáu origins × ba horizon; dashboard còn lọc target vào score Week 3–8. Historical OOF là tập khác nữa. Hãy chỉ số hàng và định nghĩa trước.

**14. Vì sao forecast tốt hơn chưa chắc cost tốt hơn?** Cost còn phụ thuộc policy, pipeline, lead time, clipping/làm tròn và trọng số holding/shortage. Metric forecast không mã hóa đầy đủ trạng thái tồn kho.

**15. Order-up-to tính thế nào?** Target = H1+H2+H3; IP = on-hand + toàn pipeline; Q = ceil(max(target−IP,0)). Forecast không làm tròn trước khi tính sai số; Q phải nguyên không âm. Benchmark có policy riêng.

**16. Lead time 2 sao lại dùng H3?** Đơn đặt đầu Week k đến đầu k+2. Origin ở cuối k−1 nên tuần nhận cách origin ba nhãn tuần. Đây là quy ước indexing, không phải lead time bị đổi thành ba.

**17. Lost sales có chuyển tuần sau không?** Không. Simulator không có backorder. Tuần sau dùng demand mới và tồn/pipeline còn lại, không cộng lost sales cũ.

**18. ML có vượt Benchmark không?** Trả lời bằng bảng và scope: các đại diện ML có cost thấp hơn Benchmark ở run đã lưu nhưng fill rate thấp hơn; pooled MAE Benchmark tốt hơn. Croston còn có cost tốt hơn LightGBM trong run này. Không giấu kết quả bất lợi.

**19. Có thực sự kiểm model và phần mềm không?** Có kiểm mới bằng tests/HTTP/Chrome, checksum, deserialization/metadata, inference từ bundles, SQL và fixed-order parity. Chỉ ra log/run hiện tại. Không lấy tests mô hình fixture làm bằng chứng đã retrain nghiên cứu.

**20. Đóng góp và hạn chế là gì?** Đóng góp là pipeline tích hợp, kiểm chứng và DSS giải thích quyết định. Hạn chế gồm observed sales khác latent demand, ít trials, test ngắn, prior exposure, thiếu external unseen data, knobs legacy và chưa chứng nhận production. Không khẳng định thuật toán mới toàn cầu hoặc global optimum.

## 6. Khi chưa có bằng chứng

Dùng cấu trúc trả lời: **kết luận có giới hạn → nguồn cụ thể → điều chưa kiểm**. Ví dụ: “Trong run này cost giảm nhưng fill thấp hơn; em dùng Bảng 5.4. Em chưa có unseen test để khẳng định tổng quát.” Không đoán một con số hoặc tên trường/GVHD để trả lời trôi chảy.

60 câu phản biện và tài liệu sâu hơn của bản nghiên cứu vẫn ở [DEFENSE_QUESTIONS.md](DEFENSE_QUESTIONS.md). Chúng là nguồn luyện thêm, không yêu cầu biến mọi phần nâng cao thành trọng tâm slide.

## 7. Những việc sinh viên phải tự hoàn thành

- [ ] Đọc và tự tính một đơn từ dữ liệu thật, rồi đối chiếu trace/CSV.
- [ ] Tự mở app bằng chuột, đổi filter, chọn dòng và tải file.
- [ ] Tự giải thích từng nhóm feature và một temporal fold.
- [ ] Diễn tập có đồng hồ; ghi máy, commit, thời gian và người góp ý.
- [ ] Nhận mẫu trường/rubric và điền thông tin hành chính thật.
- [ ] Nhờ GVHD duyệt cách dùng số liệu, kết luận và bản nộp.

Các ô này chưa được công cụ tự đánh dấu vì cần chính sinh viên/giảng viên thực hiện. Không thể xác nhận sẵn sàng bảo vệ chỉ từ việc tests đạt.
