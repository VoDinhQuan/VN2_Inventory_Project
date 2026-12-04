# Checklist và kịch bản demo bản chốt

Không train/replay/tuning trong demo. Tên đề tài: **ỨNG DỤNG HỌC MÁY TRONG DỰ BÁO NHU CẦU VÀ TỐI ƯU HÓA CHÍNH SÁCH HÀNG TỒN KHO NGÀNH BÁN LẺ: NGHIÊN CỨU THỰC NGHIỆM TRÊN BỘ DỮ LIỆU VN2.**

## Kịch bản gợi ý 5–7 phút

| Bước | Thao tác thật | Lời giải thích và bằng chứng |
|---|---|---|
| 1 | Mở launcher, URL gốc, Tổng quan | DSS nghiên cứu, không kho real-time. Nêu model/phạm vi; đọc cost và fill cùng nhau |
| 2 | Store0, chọn Product182; sang Phân tích dữ liệu; Đặt lại | Cặp thực, filter chung/persistence. Phân biệt lượng bán0 và In Stock=False |
| 3 | Dự báo; LightGBM; chọn cặp/origin, H1–H3, lookback52 | Origin là tuần cuối đã biết. Model và dự báo đã lưu, đổi filter không train |
| 4 | So sánh; năm đại diện rồi toàn bộ16; đổi sắp xếp | Chỉ ra Croston/LGBM/CatBoost so Benchmark, kể cả score bất lợi; không đồng nhất MAE thấp với cost thấp |
| 5 | Tồn kho; chọn model/snapshot | On-hand khác pipeline; Week1–2 là setup, score3–8. Lost sales không backorder |
| 6 | Đặt hàng; Week1, chọn dòng; mở công thức | Inventory position, H1–H3, target, dự kiến trước nhận hàng, số nguyên không âm; trace khớp orders cũ |
| 7 | Tìm chuỗi không có kết quả rồi tải CSV | Empty state rõ; CSV vẫn599 cặp theo template. Không gửi đơn ra hệ thống ngoài |

Kết thúc bằng scope QA và hạn chế nghiên cứu. Nếu hội đồng hỏi SHAP, chỉ đúng OOF H1 provenance. Nếu hỏi policy tối ưu, chỉ nói tốt trong tập cấu hình/validation đã xét, không nói global optimum. Không tự chọn/tối ưu theo Official Test khi thuyết trình.

## Checklist bằng chứng phần mềm

- [x] Đúng nhánh/baseline; source UI, dataset, DB, models và frozen results được đối chiếu SHA; không có train hoặc Official run mới.
- [x] Trình duyệt thật đủ sáu trang; filter/reset/persistence, H1–H3, 5/16, tồn kho và giải thích dòng.
- [x] 12 CSV tải từ browser; submissions599/thứ tự/quantities kiểm SQL và trường hợp lọc rỗng.
- [x] SQLite `integrity_check` và `foreign_key_check`; registry372 hashes khớp.
- [x] Full snapshot336 cũ được kiểm lại XML/collection/source; root333/2/1 giữ là FAIL; không sửa guard.
- [x] Ảnh sáu trang, bảng kết quả có nguồn, sơ đồ/ERD/luồng forecast–order chỉnh sửa được; bản thảo gốc giữ nguyên.
- [x] Inventory offline và manual hiện hành; runtime requirements kiểm môi trường hiện có.
- [ ] Tác giả/GVHD xác nhận quyền gửi toàn bộ dữ liệu/PDF/code bên thứ ba; release chưa phát hành public bundle.
- [ ] Kiểm cài sạch và wheelhouse offline trên máy bảo vệ; hiện chưa chứng nhận.
- [ ] Diễn tập trên máy bảo vệ, projector/zoom và thử tắt mạng; chuẩn bị ảnh nếu ứng dụng không khởi động được.
- [ ] Nhận mẫu trường, hoàn thiện thông tin hành chính, dàn trang, kiểm đạo văn và duyệt GVHD.
- [ ] Sinh viên tự giải thích công thức/limitations và diễn tập trong thời lượng trường; không dùng QA UI để đóng findings khoa học.

Ảnh dự phòng tại `reports/thesis_release/20261204/figures/`. Khi demo lỗi thiếu asset/checksum, dừng và mở ảnh/evidence với lời giải thích rõ, không gọi ảnh tĩnh là chức năng đang chạy.
