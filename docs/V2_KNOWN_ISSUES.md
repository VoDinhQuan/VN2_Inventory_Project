# Vấn đề còn mở trước khi triển khai V2

Ngày 01/12/2026. Nguồn đầy đủ: `reports/phase13/audit_findings.json` và `PHASE13_AUDIT.md`. Không thay thế hoặc sửa lại KNOWN_LIMITATIONS củaV1.

## High cần kiểm soát đúng gate

- P13-001: cấu hình estimator/training chưa điều khiển toàn bộ quaYAML; sampler seed khác estimator seed. Guard canonical V1 chỉ là containment, chưa là V2 factory hoàn chỉnh.
- P13-004: legacy import API có thể bỏ qua completeness/value checks; supported CLI đã có guard nhưng public helper cũ giữ nguyên.
- P13-005: runner/registry cũ có đường ghi cố định; chỉ dùng adaptersread-only vàV2 write-once paths.
- P13-006: V1cost-only không giải bài toánservice constraint; không nhận giảm cost là tăngservice. Phase 16phải báo infeasible/violation/fallback đúng.
- P13-007: không có unseenOfficial TestchoV2; lịch sử cũng đã quan sát. Nestedwalk-forward chỉ khắc phục lookahead của quy trình, không tạo independentexternalvalidation.
- P13-014: code clone chưa có đủ165models/304resultfiles/DB; reference/notebooks đã được usertrack ở4083. Cần asset handover cómanifest/permission vàclean workflow, không bắt chạy lạiOfficial Test.

## Medium và Low

CatBoost constant pool/early-subset contract; missingADIv1; HPO2 trials/1seed; weight/imputation vàfeatureablation chưa đầyđủ; hardcodeddates/dimensions; quantilecalibration/joint uncertainty; statisticaldependence; trustedjoblibboundary; CVE/wheelhashaudit chưa có; UI–CLIcoupling/typecoverage; audittoolwriteeffects; schooltemplate/title/deck/rehearsal. Tất cả có owner phase vàtiêu chínghiệm thu trong finding register.

Không có Critical được xác minh trong phạm vi Phase 13. Đây không là chứng minh không tồn tại mọi lỗi. Source/models/data/config/DB/resultsV1 không đổi; chưa sửa thuật toánV2 hoặc tạo kết quảV2. Phase 14–20giải quyết đúngscope, không tự chuyểnHigh thànhresolved vìđã cókếhoạch.
