# Graduation Final — Báo cáo hoàn thiện

Ngày 03/12/2026. Nhiệm vụ là thu gọn phạm vi học máy và tài liệu để phù hợp đồ án đại học, bảo toàn website Retail Analytics và kết quả nghiên cứu đã khóa. Không đổi thuật toán, feature, params, trọng số, simulator, policy, database hoặc dữ liệu để cải thiện thành tích.

## A. Baseline và nhánh Git

Baseline UI là `5917b159`. Kiểm tra GitHub bằng connector và `git ls-remote` xác nhận nhánh yêu cầu đã tồn tại ở `a010896b`, chỉ thêm `docs/ML_GRADUATION_SCOPE.md`. Commit đó là hậu duệ trực tiếp của baseline, không có khác biệt UI/research. Nhánh cục bộ được tạo theo nhánh remote để giữ tài liệu người dùng, không reset/force push hoặc merge main.

Snapshot trước sửa có **2.045 file**, gồm **55 file website/cấu hình/launcher**. Loại cache và môi trường tái lập cũ `reports/qa/clean_env`, `reports/qa/work` khỏi snapshot canonical; không xóa chúng. Lượt quét rộng đầu tiên đã dừng trước khi xuất baseline vì đi vào venv cũ; lượt baseline chính ghi rõ phạm vi loại trừ. Metadata và bản sao checklist/scope trước sửa ở `evidence/20261203_final/`.

## B. Phạm vi chính và phần nâng cao

| Vai trò | ID / phương pháp | Policy |
|---|---|---|
| Đối chứng chính thức | EXP01 / Official Benchmark | Chính thức riêng |
| Đối chứng dễ hiểu | EXP02 / Moving Average 26 | Order-up-to |
| Đối chứng gián đoạn | EXP03 / Croston | Order-up-to |
| ML đại diện | EXP06S / LightGBM Mask + Scaling | Order-up-to |
| ML đại diện | EXP05S / CatBoost Raw + Scaling | Order-up-to |

Nhóm này đã có trong UI và được người dùng chốt; không lựa chọn lại bằng test. Toàn bộ 16 cấu hình, SBA/ETS/seasonal naive, quantile/SHAP, ABC–XYZ/SBC và các policy bổ sung vẫn ở hệ thống/phụ lục. Không thêm họ thuật toán mới. CatBoost mask + scaling trong kết quả historical nâng cao được phân biệt với CatBoost raw + scaling của EXP05S.

## C. Cấu trúc và mã nguồn

Không có refactor production code vì chưa có lợi ích đủ rõ để đổi imports, đường dẫn bundle hoặc serialization. Phần đơn giản hóa là đường đọc ngắn và hai entry dành riêng cho kiểm chứng/tài liệu:

- `scripts/verify_graduation_final.py`: kiểm chỉ đọc baseline, AST/imports, frozen run/journal, OOF/bundle, same-order parity, database, bindings cũ, metric scopes, Order-up-to và inference từ weights có sẵn.
- `scripts/build_graduation_report.py`: dựng bản thảo gọn từ template, nguồn số và SHA; từ chối token/selector không hợp lệ, đối chiếu với ledger gốc và hỗ trợ tái tạo chính xác.
- `tests/test_graduation_final.py`: expected values tính độc lập, zero denominator, snapshot/pipeline ban đầu, file đổi/xóa, token thiếu, selector mơ hồ và selector số tuần Sales.

Inventory source tĩnh được xuất CSV; static unused không được coi là đủ căn cứ xóa vì còn routing/runpy và bundle imports. Các module/entry nâng cao hoặc legacy được giải thích trong `docs/SIMPLIFIED_ARCHITECTURE.md`, không bị di chuyển hoặc xóa.

## D. Website và kết quả bảo toàn

Giữ nguyên byte source/assets/theme/launcher của website. Chạy lại sáu trang thật, HTTP và Chrome, filter/reset, H1–H3, bảng/biểu đồ, tab đủ 16, trace chọn dòng và CSV. CSV giữ 599 cặp dù bảng đang lọc hoặc tìm kiếm rỗng. Bản đồ ảnh và chi tiết kết quả ở [QA_REPORT.md](QA_REPORT.md).

Kiểm model bao gồm metadata/cutoff của 165 bundles và tái suy luận 3.594 giá trị bằng sáu final bundles đại diện tại origin đầu. Dự báo tái tạo khớp bản lưu, không fit mới. Tái tính 14.376 đơn Order-up-to từ dữ liệu đã biết và tái chấm cùng đơn trên simulator chính thức; không tạo order mới hoặc dùng test để tối ưu.

## E. Tài liệu bàn giao

| File | Nội dung |
|---|---|
| `docs/ML_GRADUATION_SCOPE.md` | Giữ scope từ commit người dùng, bổ sung chỉ dẫn kiểm chứng; sửa rounding chênh lệch fill từ số chưa làm tròn |
| `docs/SIMPLIFIED_ARCHITECTURE.md` | Luồng dữ liệu, ranh giới module, ERD gọn và cách đọc source |
| `docs/ML_EXPLANATION_FOR_STUDENT.md` | Mười bước ML, tám nhóm feature, categorical/scale/leakage, thuật toán và công thức đơn |
| `reports/thesis/GRADUATION_REPORT_DRAFT.md` | Bản thảo bảy chương riêng, câu hỏi nghiên cứu có kết luận, bảng/hình có nguồn |
| `docs/GRADUATION_DEFENSE_GUIDE.md` | Đường học, demo, ngân sách thời gian dự kiến, 20 câu chính và việc cần tự thực hiện |
| `docs/FINAL_CHECKLIST.md` | Phần hiện hành ở đầu; nội dung/bindings Phase12 giữ nguyên bên dưới |
| `reports/graduation_final/templates/` | Nguồn biên tập bản thảo gọn |
| `reports/graduation_final/BIBLIOGRAPHY.md` | Năm nguồn nền tảng đã đối chiếu; APA7 tạm thời, giới hạn truy cập rõ |
| README/status/changelog | Đường sử dụng hiện hành và bằng chứng mới |

Bản thảo nghiên cứu đầy đủ, template và bindings cũ vẫn nguyên vẹn; không chạy builder/verifier legacy để ghi đè chúng. Bảng gọn tách historical OOF, Official pooled và dashboard target score window. Figures mới là đồ thị mô tả dữ liệu đã lưu, không phải thí nghiệm mới. Các lỗi render/helper trung gian được giữ riêng và giải thích trong QA.

## F. Kiểm chứng và giới hạn

Xem [QA_REPORT.md](QA_REPORT.md) cho số test và source/log đúng lượt cuối. Tính đúng được kiểm bằng dữ liệu, công thức, checksum và runtime, không chỉ bằng việc có tài liệu.

Mẫu trường, thông tin hành chính, dàn trang nộp, duyệt GVHD và diễn tập cá nhân chưa có. Nghiên cứu còn tuning ít, test ngắn, observed sales khác latent demand, prior exposure, thiếu unseen external test và các giới hạn V1 đã công khai. Website giữ giới hạn cold deep-link của baseline; demo bằng launcher/URL gốc và sidebar. Không khẳng định sẵn sàng bảo vệ, production hoặc điểm số đồ án.

## G. Commit và cách dùng

Commit cục bộ trên `graduation/ml-simplified-final`; không merge main hoặc push. Mở app bằng `run_dashboard.bat`. Đọc theo README mới từ scope → giải thích sinh viên → kiến trúc → bản thảo → hướng dẫn bảo vệ. Chọn output mới cho mọi lượt kiểm chứng để giữ bằng chứng cũ.
