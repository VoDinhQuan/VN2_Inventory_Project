# Kiểm tra quyền sử dụng và đóng gói — hoàn tất 05/12/2026

Đây là rà soát bằng chứng giấy phép trong phạm vi bàn giao, không gán giấy phép mới cho tài sản bên thứ ba. Phiên bắt đầu 04/12; run ID giữ nguyên `20261204_b3712b1c` qua thời điểm sang ngày.

| Tài sản | Bằng chứng kiểm | Kết luận đóng gói |
|---|---|---|
| VN2 raw CSV và official source | README gốc mục “How to cite VN2”; trang ban tổ chức xác nhận dữ liệu free to use và yêu cầu trích dẫn | Đủ căn cứ sử dụng dữ liệu trong đồ án; chưa thấy LICENSE/SPDX riêng cho quyền phân phối lại trọn gói code/dataset. Chưa tạo public bundle |
| Winner PDF | `reference/papers/VN2_Winner_Report.pdf`; không thấy LICENSE/NOTICE kèm workspace | Chỉ liệt kê đường dẫn/SHA phục vụ provenance, không đóng PDF vào gói mới |
| HTML/PNG thiết kế | Người dùng cung cấp, Antigravity đã lưu trong reference/ui | Giữ tại chỗ; không mặc định được phát hành với giấy phép nguồn mở |
| Source đồ án / dashboard | Repository người dùng; không tìm thấy LICENSE ở project/reference (loại cache/venv/QA copies khi tìm) | Không tự thêm MIT/Apache hoặc công khai; quyền gửi trường do tác giả xác nhận |
| SQLite / processed data / model / predictions | Tài sản sinh từ VN2 và code đồ án | Giữ provenance/đường dẫn; không suy quyền phân phối dữ liệu nhúng từ việc đây là file generated |
| Dependencies | requirements có package/version, constraints; môi trường hiện tại pip check đạt | Không mang nguyên venv. Chưa tạo wheelhouse và chưa rà LICENSE/NOTICE của từng wheel để phân phối lại |

Nguồn chính: [VN2 Inventory Competition — SupChains](https://supchains.com/vn2-inventory-competition/), kiểm trực tuyến trong phiên này; mục How to cite VN2 cho phép sử dụng miễn phí và yêu cầu ghi nguồn. README cục bộ tương ứng nằm trong preservation baseline, không sửa. Đây không phải căn cứ khẳng định PDF hoặc mọi tài sản nguồn đều mang giấy phép tái phân phối.

Inventory ấn định file/bytes/SHA cần có, không chuyển quyền sở hữu hoặc cấp lại giấy phép. Không xóa file nghiên cứu khỏi repository, không upload hoặc gửi bất cứ tài sản nào trong phiên. Bản demo nội bộ hiện có tiếp tục hoạt động. Người nhận cần bộ tài sản hợp lệ và môi trường đúng phiên bản; nếu tự lấy nguồn từ ban tổ chức, chỉ dùng bản khớp SHA, không cập nhật manifest để chấp nhận bản khác.

Trích dẫn VN2 giữ theo README: Vandeput, N. (2025). *VN2 Inventory Planning Challenge*. Organized by Nicolas Vandeput (SupChains). Sponsored by Flieber, Daybreak and SupChains. https://supchains.com/vn2-inventory-competition/
