# Phase 9 — Kế hoạch và tiêu chí nghiệm thu

Ngày: 28/11/2026, Asia/Saigon. Người dùng đã cho phép Phase 9; dừng trước Phase 10. Không sửa cấu hình/mô hình hoặc chạy lại Official Test.

1. Đối chiếu schema gốc, source Phase 1–8, manifest và artifacts. Chụp checksum reference và đầu vào trước/sau.
2. Thiết kế SQLite local một người dùng: dữ liệu quan sát, initial state nguồn, registry, kết quả generated/simulated, pipeline và provenance tách rõ. Không ERP, thanh toán, khách hàng hoặc đăng nhập giả.
3. Xây schema/versioning, transaction, repositories truy vấn có cutoff và explicit test opt-in; CLI init/import portable. Import canonical Phase 8 đã hoàn tất, toàn bộ lịch sử/8 tuần evaluation, final model registry; tùy chọn nhập OOF Phase 5–6 và chạy tùy chọn này thật. Phase 7/sensitivity/ablation giữ artifacts có checksum để tra cứu, không gộp khác điều kiện thành official score.
4. Đặc tả nghiệp vụ/FR/NFR/use cases và sơ đồ Mermaid sửa được, bám đúng các lớp đã thực hiện. Ghi rõ adapter SQLite là lớp tra cứu hậu nghiệm, chưa nối vào pipeline training hiện hữu hoặc dashboard.
5. Kiểm tra FK/unique/check/rollback/idempotence, missing khác zero, cutoff và time alignment, model/policy context; đối soát database từng khóa/giá trị với đầu vào, cost/forecast metric với CSV, integrity_check và full pytest.

Nghiệm thu: đủ 67 stores/297 products/599 cặp thực; 94.043 historical observations; không tự sinh cặp; nullable values giữ nguyên. Canonical official run đủ 16 experiments/96 submissions, score benchmark 4.334 EUR; đầy đủ H1–H3 và run/model/policy/as-of. OOF không trộn final weights và giữ fit cutoff. Import lặp lại không nhân bản; lỗi rollback; phát hiện đầu vào thay đổi. SRS/use case/activity/sequence/DFD/architecture/ERD/logical/physical schema truy vết được với code, test và dữ liệu. Cập nhật status/changelog/report tiếng Việt, dừng Phase 9.
