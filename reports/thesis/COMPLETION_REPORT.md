# Báo cáo mức độ hoàn thành và việc cần làm

Ngày 29/11/2026. Đánh giá theo đầu ra và bằng chứng, không tự chấm điểm đồ án. “Hoàn thành bản thảo” khác “đã được duyệt nộp/bảo vệ”.

## Trạng thái các phần chính

**BảngC.1. Trạng thái đồ án theo module và giới hạn còn lại**

| Phần | Đầu ra thực tế | Giới hạn/chưa hoàn thành |
|---|---|---|
| Data Audit/EDA | Loader, wide→long, 599 cặp, EDA/segmentation/quality và artifacts lịch sử | Không biết nhu cầu tiềm ẩn; Master không có ngày hiệu lực |
| Features/stockout | Pipeline theo thời gian, target alignment, raw/mask/weight/imputation có code/tests | Chỉ raw/mask có thực nghiệm chính; ADI v2 chưa đưa vào frozen runner |
| Forecasting | Baseline, global LightGBM/CatBoost, quantile, rolling OOF/models | Tuning pilot; cấu hình legacy; CatBoost constant pool chưa có fallback |
| Inventory | Engine/state/pipeline, oracle/parity, sáu family cơ bản, grid hữu hạn | Chưa Monte Carlo, tối ưu toàn cục hoặc protocol mới có ràng buộc service |
| Official experiments | 16 cấu hình đã khóa, artifacts/journal, cost–service/ablation/sensitivity | Prior exposure/technical rerun; không coi là test hoàn toàn chưa thấy |
| Database/DSS | Schema/constraints/context, import thật, Streamlit 12 trang | Nghiên cứu local/read-only; không auth/ERP/SLA hay chứng nhận public deployment |
| QA/reproducibility | Phase11: 218 tests pass, DB reconciliation, same-order parity, clean historical retraining | Còn giới hạn có severity; chưa CVE/pentest hoặc chứng minh đa nền tảng/bare clone |
| Bản thảo Phase12 | 7 chương, front matter, 5 RQ có kết luận, bibliography, phụ lục, bảng/hình có nguồn | Chưa có mẫu trường, duyệt, thông tin cá nhân hoặc dàn trang nộp |
| Chuẩn bị bảo vệ | 60 câu hỏi–trả lời, giải thích thuật toán, demo, dàn ý 12 slide, script 15 phút, checklist | Chưa dựng deck thật, đo thời gian nói hoặc nghiệm thu người dùng |

Nguồn: PROJECT_STATUS, artifacts được liệt kê trong manifest/bảng bằng chứng, QA và các chương. Không quy đổi các mục thành phần trăm hoàn thành giả định hoặc gán điểm 10/10.

## Kiểm chứng tài liệu đã chạy

Chạy builder và verifier bằng venv dự án. [VALIDATION.json](VALIDATION.json) ghi kết quả thực và checksum trước/sau. Bảng định lượng so từng giá trị và support với CSV nguồn; các số lặp trong lời văn đối chiếu ledger/citation/format. Có bản kiểm tra đầu thất bại do metadata pivot và self-link của report, được lưu lại rồi sửa verifier; không sửa giá trị thực nghiệm.

Phase12 không train/tune hoặc tạo quyết định Official Test mới. Các số 218 tests/clean retrain được dẫn là evidence Phase11, không phải tests mới chạy cho Phase12. Các con số lý thuyết, quy ước và diễn giải ngôn ngữ vẫn cần GVHD kiểm tra ngữ nghĩa, không thể chứng nhận hoàn toàn bằng regex.

## Công việc còn thiếu để nộp

1. Cung cấp template/rubric và thông tin hành chính; chốt tên đề tài, ngành, người hướng dẫn và quy định APA hay chuẩn khác. Hiện APA7 là tạm thời.
2. Sinh viên/GVHD rà lại câu hỏi nghiên cứu, diễn giải công thức, claim về đóng góp và giới hạn. Kiểm tra quy định sử dụng công cụ hỗ trợ/AI, nguồn và quyền phân phối tài sản.
3. Dàn trang DOCX/LaTeX/PDF, mục lục/số trang/danh sách bảng–hình theo mẫu trường. Chưa tạo bản in hoặc chữ ký giả.
4. Dựng slide từ outline; luyện bài nói có đồng hồ. Script ngân sách15phút chưa được đo khi nói thật; dành thời gian cho demo và câu hỏi.
5. Chuẩn bị máy demo có đúng assetbundle. Chạy QA trên máy đó, đọc failure/skip nếu có; không chạy lại Official Test như bước khởi động.
6. Lưu bản nộp/commit/checksum và backupoffline hợp lệ. Không publicpush dữliệu/model/reference khi chưa rõ quyền.

## Cách chuẩn bị phản biện

Đọc 60 câu, ưu tiên các nhóm: zero–missing–stockout; origin–target–arrival; cutoff và future flags; forecast metrics so với cost; cost–service trade-off; prior exposure/technical rerun; provenance/reproducibility. Tập trả lời bằng ba phần: kết luận ngắn, artifact/công thức hỗ trợ, điều kiện hoặc giới hạn.

Trong demo, đi từ overview đúng scope tới forecast/orders của một cặp thực, rồi so benchmark–Croston và What-if historical riêng. Nếu không chạy được live app, nói rõ đang xem evidence/ảnh đã lưu. Khi hội đồng hỏi về phương pháp chưa có kết quả, câu trả lời đúng là “chưa triển khai/đánh giá trong phạm vi này”, không đoán số hoặc hứa đã hoàn thành.

Đồ án có nội dung nghiên cứu/phần mềm và bằng chứng kiểm tra trong phạm vi nêu trên; việc đủ điều kiện nộp hay bảo vệ cần giảng viên và nhà trường xác nhận. Dừng tại Phase12, không tự mở thí nghiệm mới để cải thiện số liệu.
