# Phase 13.1 — Kế hoạch khắc phục audit

Phạm vi: sửa IR13-001..004 trong namespace mới `audit_tools/phase13_1`; không thay V1 hoặc evidence đã chốt. Dùng Python 3.11.9 từ venv. Snapshot trước sửa: `reports/phase13_remediation/preflight_20261201T234947_36c3df1a/protected_snapshot.json` (hash bytes thực).

Nghiệm thu: validator fail closed với JSON/schema/coverage/findings/XML/collection/exit codes/hashes; inventory kết hợp filesystem và cả tracked/untracked/ignored Git; write-once staging/publication/failure logs; counts động; regression tests âm thực thi implementation thật; full existing suite; hash trước/sau, baseline/V1 manifest và protocol chronology được kiểm. Mỗi run có ID, output-dir, commands/runtime/exit/logs/XML/manifest riêng. Không HPO, không V2 training, không orders mới, không tự chuyển Phase14.

Giữ nguyên 19 findings gốc. Chỉ đánh giá resolution của bốn findings Independent Review trên công cụ phiên bản mới. Nếu thiếu bằng chứng, không kết luận PASS.
