# Kế hoạch Graduation Final — 03/12/2026

## Baseline và phạm vi

UI baseline `5917b159`. Nhánh GitHub `graduation/ml-simplified-final` đã được kiểm tra: commit `a010896b` chỉ thêm `docs/ML_GRADUATION_SCOPE.md`, kế thừa nguyên baseline UI. Nhánh cục bộ được tạo từ nhánh đó để bảo toàn tài liệu người dùng; không reset, force push hoặc merge main.

Giữ nguyên byte toàn bộ website, launcher, model, feature, simulator, policy, dataset, configs nghiên cứu, database, kết quả và evidence cũ. Chỉ cập nhật các tài liệu được yêu cầu, thêm công cụ kiểm chứng chỉ đọc và tests cho công cụ mới khi có ích. Chưa có lý do để refactor production code vì năm cấu hình đại diện và luồng Order-up-to đã hiện hữu.

## A–G và tiêu chí nghiệm thu

1. **A:** lưu Git/remote comparison, SHA-256 và inventory; đọc source/metadata, kiểm dependency bằng AST và phân biệt static reachability với sử dụng động.
2. **B:** hai họ ML, ba đối chứng và năm ID được yêu cầu; 16 cấu hình giữ nguyên. Chỉ thay phạm vi trình bày, không thay mô hình khoa học đã đóng băng.
3. **C:** cung cấp một lệnh kiểm chứng chỉ đọc; giải thích entry points hiện có, không di chuyển/xóa module hoặc đổi import/serialization.
4. **D:** checksum website/launcher và kiểm sáu trang, bộ lọc, H1–H3, trace, CSV 599 cặp trên HTTP/Chrome thật.
5. **E:** tạo bản thảo bảy chương rút gọn riêng, sơ đồ và tài liệu sinh viên/bảo vệ. Số liệu được trích từ artifact qua bindings/nguồn/SHA, phân biệt pooled/score window/historical/what-if. Giữ nguyên bản nghiên cứu và bindings cũ.
6. **F:** kiểm import, deserialize model tin cậy sau checksum, suy luận bằng trọng số đã lưu, database/metrics, kiểm conservation/lead time/Order-up-to, full pytest và browser. Mọi output theo run mới, không gọi helper cũ nếu helper ghi đè evidence.
7. **G:** cập nhật README/status/changelog/checklist và commit cục bộ trên nhánh yêu cầu. Không push.

Chỉ đánh dấu đạt các kiểm tra đã chạy với exit code/bằng chứng. Tài liệu trường, hành chính, định dạng nộp, diễn tập của sinh viên và unseen external test chưa cung cấp phải giữ trạng thái chưa hoàn thành. Không tự chấm điểm hoặc tuyên bố sẵn sàng bảo vệ.
