# Phase 11 — Independent review / QA / reproducibility audit

Ngày 28/11/2026. Chỉ audit và sửa lỗi kiểm chứng được; không mặc định test/report cũ là bằng chứng đủ. Không thay mô hình/phương pháp đã khóa hoặc chạy lại quyết định Official Test để chọn policy.

1. Ghi baseline Git/raw/model/DB/artifact checksums; đọc source/data/protocols và phân loại phạm vi bằng chứng.
2. Độc lập kiểm tra chronology/cutoff/horizon/stockout/metrics/inventory, frozen manifest và journal, replay cùng bộ đơn đã lưu cho parity (không phát sinh đơn mới).
3. Thêm adversarial/edge regressions; tái hiện lỗi trước sửa, lưu severity/impact/fix/status. Frozen source giữ nguyên; fixes ngoài frozen layer hoặc version riêng nếu cần. Sai phương pháp ảnh hưởng test phải công khai, không silent rerun.
4. Build runner không ghi đè bằng chứng cũ; full unit/integration/regression, DB checks và real dashboard smoke. Kiểm tra dependency/secrets/portable paths và report-code consistency.
5. Tái lập trong interpreter/environment mới nếu khả thi, output sandbox riêng; báo chính xác baseline/ML/CLI nào thực chạy, không gọi inference replay là full retraining. Không đè artifacts/results ban đầu.
6. Báo cáo TEST_REPORT/CODE_REVIEW/DATA_LEAKAGE_AUDIT, REPRODUCIBILITY_GUIDE/KNOWN_LIMITATIONS/README, readiness từng module và lỗi tồn tại. Không tự chấm điểm hoặc tuyên bố sẵn sàng bảo vệ.

Tiêu chí: full tests có số thật/XML; mọi edge user yêu cầu có test hoặc hạn chế được chỉ rõ; zero critical/high findings chưa được đánh giá ảnh hưởng; input hashes trước/sau không đổi, regression fixes có bằng chứng; runner tổng hợp exit code trung thực, không update manifests frozen. Dừng trước Phase12.
