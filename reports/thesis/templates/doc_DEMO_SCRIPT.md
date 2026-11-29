# Kịch bản demo phần mềm — bản chuẩn bị bảo vệ

Mục tiêu: minh họa dữ liệu → forecast → state/đơn → đánh đổi → truy vết. Thời lượng demo riêng khoảng 5–7 phút nếu hội đồng cho phép; trong bài nói15 phút chỉ dành đoạn minh họa ngắn. Thời gian dưới đây là dự kiến, chưa được nghiệm thu bằng rehearsal thực.

## Chuẩn bị trước giờ demo

1. Dùng asset bundle đúng hash và database đã import; mở README/USER_MANUAL để sẵn.
2. Kiểm tra `.venv/Scripts/python.exe --version`, `pip check`; chạy `scripts/run_all_checks.py` trước buổi bảo vệ nếu đủ thời gian, lưu summary mới và đọc kết quả, không chạy Official Test để kiểm tra app.
3. Chạy `.venv/Scripts/python.exe -m streamlit run dashboard/app.py --server.address=127.0.0.1`; chỉ mở localhost, không bật Agent API khi sử dụng thông thường.
4. Chuẩn bị tab overview/forecast/orders/whatif và bảng comparison. Chọn cặp thực trong UI, không nhập mã đoán. Đặt date rộng bao phủ Week 1–8 và run EXP01 trước.
5. Có bản PDF/Markdown báo cáo và ảnh đã có để dự phòng. Nếu server lỗi, trình bày rõ đang xem evidence đã lưu, không giả đó là demo trực tiếp.

## Trình tự demo đề xuất

| Thời gian dự kiến | Thao tác thật | Điều cần nói / kết quả mong đợi |
|---|---|---|
| 0:00–0:45 | Overview, EXP01, allstores/products, date toàn score | Nêu {{hist.pairs}} cặp thật, benchmark {{EXP01.score}} EUR; đây là tồn/kết quả mô phỏng |
| 0:45–1:30 | Explore/quality/demand | Chỉ lịch sử mặc định; giải thích zero≠missing≠stockout, không dùng test để EDA |
| 1:30–2:20 | Forecast, chọn cặp hợp lệ và origin có artifact | Chỉ target H1–H3/actual hậu kiểm; nêu fit cutoff, không fit lại khi đổi filter |
| 2:20–3:20 | Orders, origin Week 0 hoặc origin có decision | Chỉ on-hand, pipeline, projected, target, Orders, lý do; đơn đến k+2 |
| 3:20–3:50 | Tải CSVVN2 | Mở file599 cặp đúng template; filter SKU không làm export thiếu cặp |
| 3:50–4:40 | Compare, Croston và benchmark, cùng scope | Nêu cost {{EXP03.score}} EUR nhưng fill {{EXP03.fill_rate}}%; không giấu service giảm |
| 4:40–5:40 | What-if, chọn history rộng, đổi shortage hoặc coverage, nhấn Chạy mô phỏng | Kết quả scenario tách official; dùng MA26 historical/warm-up, không tự tune ML |
| 5:40–6:20 | Explain/export | SHAP rollingH1 version, checksum/manifest; chỉ nguồn và giới hạn |

Nguồn: chức năng và bộ lọc trong `dashboard/app.py`, services, USER_MANUAL và28 interactionsmoke Phase 11. Chọn model/origin thực trong dropdown; nếu lọc date làm mất origin thì mở rộng ngày, không tạo forecast mới giả. Không đặt KPI của một SKU cạnh tổng benchmark rồi gọi là giảm cost cùng scope.

## Tình huống phản biện tại chỗ

- **Đổi cửa hàng/sản phẩm:** dùng dropdown để giữ cặp thực, mở qua trang khác chứng minh filter được giữ.
- **Không có dữ liệu:** thu hẹp date về test on ly ở demand, giải thích empty state rồi khôi phục khoảng historical; không coi là app đã mất data.
- **Đổi lead time:** chỉ What-ifhistoricalL1–3 với warm-up tương ứng; nói rõ không đổi rule của Official Test đã lưu.
- **Hỏi retrain:** chỉ command/config/logartifact, không huấn luyện lại trên sân khấu hoặc chọn params theo đề nghị từ test.
- **Thiếu model hoặc DB:** hiển thị error có hướng dẫn và dừng luồng phụ thuộc; không xóa artifact để giả lập lỗi trên bản nghiệm thu, dùng test đã lưu nếu cần minh họa.

Sau buổi demo, Ctrl+C server. Ghi ngày/commit/scope của buổi diễn tập vào checklist; không sửa số liệu frozen để khớp câu trả lời. Phần mềm chưa có auth/ERP hoặc gửi đơn thật, không trình bày các chức năng đó như đã có.
