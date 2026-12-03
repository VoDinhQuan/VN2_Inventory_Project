# Checklist Graduation Final — cập nhật 03/12/2026

Phần này phản ánh lượt hoàn thiện hiện tại; checklist Phase 12 phía dưới giữ nguyên làm lịch sử và để bảo toàn evidence bindings. Dấu [x] chỉ việc đã có bằng chứng, không thay cho duyệt GVHD hoặc diễn tập cá nhân.

- [x] Chốt LightGBM/CatBoost, ba đối chứng và năm cấu hình đại diện; giữ đủ 16 cấu hình.
- [x] Giữ nguyên website Retail Analytics, launcher và tài sản nghiên cứu theo baseline SHA.
- [x] Kiểm mới source/imports, model metadata/inference, OOF, SQLite, order arithmetic và fixed-order parity.
- [x] Full suite cuối 322 test đạt, 0 failure/error/skip; ba warnings cũ được ghi nhận.
- [x] HTTP đạt 21 thao tác; Chrome chạy đủ sáu trang, filter/H1–H3/chọn dòng/CSV; ảnh mới được lưu riêng.
- [x] Có bản thảo bảy chương rút gọn riêng, tài liệu giải thích sinh viên, kiến trúc và hướng dẫn bảo vệ.
- [x] Số trong bản thảo được dựng từ nguồn thật qua bindings; pooled/score-window/historical/what-if được phân biệt.
- [ ] Nhận và áp dụng mẫu/rubric/chuẩn trích dẫn của trường; hiện APA 7 tạm thời.
- [ ] Cung cấp thông tin hành chính thật và hoàn thiện bản dàn trang nộp.
- [ ] Sinh viên tự thao tác demo, tự giải thích một fold và một đơn, diễn tập có đồng hồ.
- [ ] GVHD duyệt nội dung/kết luận và phiên bản nộp.
- [ ] Kiểm quyền phân phối, bộ tài sản offline và khả năng cài/chạy trên máy trình diễn khác.

Chi tiết: [hướng dẫn bảo vệ](GRADUATION_DEFENSE_GUIDE.md), [bản thảo gọn](../reports/thesis/GRADUATION_REPORT_DRAFT.md), [QA mới](../reports/graduation_final/QA_REPORT.md). Không tự gán điểm hoặc chứng nhận production/sẵn sàng bảo vệ từ tests.

---

# Checklist trước khi nộp và bảo vệ

Ngày 29/11/2026. Dấu[x] chỉ việc có bằng chứng; ô[ ] là việc chưa hoàn thành hoặc cần chính sinh viên/giảng viên xác nhận. Không thay trạng thái thành[x] chỉ vì đã có kế hoạch.

## Nội dung và tính trung thực

- [x] Có bản thảo 7 chương, frontmatter, thuật ngữ, bibliography APA7 tạm thời và bảng RQ–bằng chứng–kết luận.
- [x] Bảng/hình có số, tiêu đề, nguồn và nhận xét; mọi table định lượng lấy artifact, lưu checksum.
- [x] Phân biệt Sales/latent demand/demand simulator, raw/proxy/generated/simulated và historical/official/what-if.
- [x] Nêu cả cost/service và ML không vượt mọi baseline; không dùng test để chọn params trong Phase 12.
- [x] Công khai aborted run/prior exposure, Monte Carlo chưa làm, guard legacy và giới hạn QA.
- [x] Nguồn bibliography được xác minh, không bịa DOI/tác giả; không copy winner report.
- [ ] Giảng viên duyệt các RQ, cách diễn giải, kết luận và mức độ đóng góp.
- [ ] Sinh viên đọc lại từng công thức, bảng và câu hỏi; chỉ giữ những điều có thể tự giải thích.

## Quy định và hồ sơ trường — chưa có

- [ ] Nhận mẫu báo cáo/rubric, quy định trích dẫn, font, lề, độ dài, số trang, phụ lục và thời lượng bảo vệ.
- [ ] Điền tên trường/khoa/ngành, sinh viên/mã số, GVHD, khóa, năm tốt nghiệp và tên đề tài chính thức.
- [ ] Hoàn thiện bìa, lời cam đoan/lời cảm ơn, phê duyệt/chữ ký theo quy định, không giả lập thông tin.
- [ ] Dàn trang DOCX/LaTeX/PDF theotemplate; sinh mục lục, danh sách bảng/hình, số phương trình và kiểm tra font tiếng Việt.
- [ ] Kiểm tra quyền phân phối dữ liệu/source/PDF; không push công khai asset khi bản quyền chưa rõ.
- [ ] Kiểm tra đạo văn theo công cụ và quy định trường; chưa có kết quả tỷ lệ tương đồng để báo.
- [ ] Xác nhận quy định của trường về công cụ AI và khai báo hỗ trợ nếu được yêu cầu; sinh viên tự chịu trách nhiệm hiểu, kiểm chứng và giải thích nội dung nộp.

## Kỹ thuật và bàn giao

- [x] Có QA218 tests thực Phase 11, clean venv retrain và same-order parity; không gộp thành thử nghiệm Phase 12 mới.
- [x] Có README, requirements, manifest, checksum, DB schema/model metadata và hướng dẫn tái lập.
- [x] Có 60 câu phản biện, giải thích thuật toán, demo, slide outline và script 15 phút dự kiến.
- [ ] Kiểm tra nộp đủ asset bundle hợp lệ; bare Git clone không chứa tất cả models/data/DB.
- [ ] Chạy mới scripts/run_all_checks.py trên máy trình diễn, nếu đủ tài nguyên; đọc status/skip/error, không coi test XML cũ là kết quả máy mới.
- [ ] Tự thực hiện setup/demo ở máy trình diễn; kiểm CSVVN2 đủ template và phạm vi score.
- [ ] Chuẩn bị bản sao offline, cáp/máy chiếu, power và fallback ảnh/report; ghi rõ fallback không phải live app.
- [ ] Kiểm tra không có secret/dữ liệu nhạy cảm trong zip/slide/logs; joblib chỉ từ nguồn tin cậy.
- [ ] Đánh giá lại các giới hạn còn mở: CatBoost constant pool, missing ADI v1, knobs legacy; không sửa âm thầm thành model test mới.

## Diễn tập và chốt phiên bản

- [ ] Dựng slide/deck thật từ outline; chưa tạo PPTX trong Phase 12.
- [ ] Nói thử có đồng hồ, tổng thời gian và demo thực; chỉ chốt15 phút sau khi đo.
- [ ] Tập trả lời một câu bằng kết luận, bằng chứng, giới hạn; biết từ chối đoán khi“chưa có thí nghiệm”.
- [ ] Rà soát số slide/report cùng artifact ledger, đặt tên file phiên bản nộp và backup hash.
- [ ] Có GVHD đồng ý chốt bản nộp, ngày nộp và quy trình bảo vệ; không tự coi QA pass là đã được bảo vệ.

Nhật ký diễn tập/chốt: **CHƯA THỰC HIỆN**. Sinh viên bổ sung ngày, máy, commit, thời gian, người góp ý và vấn đề cần sửa. Các giới hạn khoa học cần được trình bày, không nhất thiết phải thêm thử nghiệm mới trước nộp nếu GVHD chấp thuận phạm vi.
