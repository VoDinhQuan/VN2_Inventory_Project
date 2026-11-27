# Phase 4 — Kế hoạch và nghiệm thu

Đọc AGENTS, status, Data Dictionary, EDA và kiểm thử hiện có trước triển khai. Chỉ sử dụng historical đã audit để chạy smoke; không chạy Official Test để lựa chọn phương án.

Đầu ra: raw/mask/weight/historical preprocessing có provenance, feature builder chung training/inference, dynamic scaling theo origin, direct targetH1–H3 không vượt cutoff, YAML ablation và dictionaries. Kiểm thử expected tính tay, future perturbation đủ4methods và không có cờ mới; chạy smoke trên599cặp thật, sau đó toàn bộ pytest. Giữ checksum reference/processed, cập nhật status/changelog và dừng trước Phase5.

Nghiệm thu không yêu cầu chứng minh accuracy/cost cải thiện: chưa huấn luyện hoặc chọn phương án tốt nhất. Imputation chỉ là proxy, không xác minh được cầu thật. NaN giữ riêng, không dùng test hoặc các thống kê EDA toàn kỳ làm feature ngược thời gian.
