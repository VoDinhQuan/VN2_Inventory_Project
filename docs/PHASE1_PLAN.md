# Phase 1 — Kế hoạch và nghiệm thu

Phạm vi được yêu cầu: Data Audit & Data Loading. Đọc lại AGENTS, trạng thái, README và ba script VN2 trước triển khai. Không chạy benchmark/simulator, không huấn luyện và không xây dashboard.

1. Kiểm tra checksum reference so với Phase 0, đọc cấu trúc và giá trị để xác nhận schema thực.
2. Loader nhận đường dẫn qua cấu hình/CLI; validate khóa, schema, calendar và kiểu nullable. Không điền thiếu hoặc loại dòng; lịch sử chỉ đọc Week 0 và cờ đến cutoff. Official test chỉ qua API riêng.
3. Audit tất cả CSV: encoding, byte size, dtype, missing/duplicate/invalid values; đối chiếu snapshot theo khóa/thời gian, thứ tự template và hierarchy. Phân tích zero/stockout chỉ trên lịch sử.
4. Xuất lịch sử long đã join, dictionary, bảng thống kê và manifest. Notebook dùng cùng API, không lặp thuật toán.
5. Chạy pytest với dữ liệu thật và fixture lỗi nhỏ chỉ để kiểm thử, không thay thế dữ liệu VN2. Chạy notebook và CLI thực tế; đối chiếu checksum sau chạy.

Đạt khi: giữ 599 cặp thực tế; 94.043 hàng lịch sử (599×157); không có test trong historical; không mất missing/zero; join theo Store/Product/date không nhân dòng; mọi file Week 1–8 được kiểm tra tính toàn vẹn nhưng không xuất nhu cầu test; báo cáo rõ anomalies thay vì tự sửa; test thực tế pass; cập nhật status/changelog và dừng trước Phase 2.
