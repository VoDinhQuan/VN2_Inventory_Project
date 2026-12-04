# Chốt phần mềm VN2 Intelligence — 05/12/2026

Nhánh `ui/antigravity-final-redesign`, baseline ứng dụng `b3712b1c`. Dừng phát triển tính năng; giữ nguyên `dashboard/graduation_app.py`, toàn bộ dashboard/src/config/models/database/results và bản thảo nghiên cứu gốc. Không train, tuning, replay Official Test, đổi policy, redesign, đóng findings, push hoặc merge.

## Bàn giao hiện có

- Manual, hướng dẫn offline, demo/checklist và test profiles tại `docs/release/`.
- Phiên bản báo cáo cập nhật riêng `reports/thesis_release/20261204/`: bản thảo gộp, bảng16/năm đại diện/horizon/tuần, source ledger, sáu ảnh mới và bốn sơ đồ Mermaid/SVG/PNG. Không sửa `reports/thesis/`.
- `scripts/verify_offline_release.py`: kiểm byte/hash/path/DB, fail closed, bảy regression cases thực thi CLI thật. Không phải module forecasting mới.
- File inventory offline cuối `offline_files.json`/CSV và `offline_verification.json`; manifest phát hành và các bằng chứng được SHA ở `release_manifest.json`. Manifest không tự hash chính nó; giữ bản SHA tin cậy ngoài inventory khi chuyển máy.
- Run này và mọi log thất bại đều tách riêng, không ghi đè bằng chứng Antigravity/V1. Không tạo ZIP public hoặc mang nguyên cache/venv/QA copies vào gói demo.

## Tài sản và dung lượng đã đo

Checkpoint trước cập nhật tài liệu có525 file, **751.315.246 byte (~716,51 MiB)** cho demo đầy đủ registry; bản cuối thêm CLI/manual/report và có inventory chính xác riêng. Database chiếm702.697.472 byte;165 model bundles11.250.936 byte. Bỏ cache/.git/QA workspace khỏi danh sách đề xuất, không xóa chúng khỏi repository. Dung lượng thư mục thực theo logical bytes và những đường dẫn loại trừ ở `folder_sizes.json`; đây không phải dung lượng disk allocation hoặc số file của toàn máy.

Thành phần cần giữ: SQLite/schema; dashboard/assets/style/theme; src/scripts/configs được import; models final và OOF để registry kiểm đủ; raw/processed/official/OOF/policy/SHAP/runtime/manifests có liên kết trong DB; requirements cùng constraint file; manual và launcher. `database_checks.json` xác minh372 Artifacts,29 Models,165 ModelArtifacts,599 StoreProducts,35 SimulationRuns (gồm historical và official), không diễn giải35 là35 cấu hình Official.

Không dùng bare clone như bộ chạy offline. `requirements-runtime.txt` và constraint đã khớp môi trường; `requirements-qa.txt` và `requirements-browser-qa.txt` dành QA tùy chọn. Chưa tạo wheelhouse mới hoặc thử cài sạch. `run_dashboard.bat` chuyển về root, kiểm venv và trỏ đúng entry localhost; giữ nguyên vì không có lỗi cần sửa trong phạm vi release.

Quyền: trang chính thức VN2 cho phép sử dụng dữ liệu và yêu cầu trích dẫn; chưa thấy giấy phép đầy đủ cho việc phân phối lại mọi code/PDF/raw/assets. Không tự gán license. Xem `REDISTRIBUTION_REVIEW.md` và hướng dẫn offline; inventory không phải quyền phân phối. Tài sản trên workspace được bảo toàn, chưa gửi đi.

## Kết luận nghiệm thu

Sáu trang chạy thật,45 browser actions và12 CSV khớp SQL;44 UI tests mới +7 CLI regressions đạt. SQLite integrity/FK,372 artifact SHA và16 cấu hình đối chiếu số học đạt. 336 full snapshot tests của baseline được kiểm lại XML/collection/source, không nói chạy full mới. Root giữ333 pass/2 fail/1 error; hai UI references không di chuyển vì ảnh hưởng đường dẫn bằng chứng/công cụ. Không thay frozen guard để ép pass.

Phần mềm có thể chuyển sang viết báo cáo trong **phạm vi local đã thử**. Điều kiện bàn giao máy khác: đúng assets/môi trường, quyền gửi bộ dữ liệu/PDF, kiểm offline/cài sạch và rehearsal trên máy bảo vệ. Những mục này cùng dàn trang/GVHD và các findings khoa học chưa được nghiệm thu thay. Hồ sơ QA chi tiết ở `QA_REPORT.md`.
