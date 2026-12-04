# Trạng thái dự án VN2

Cập nhật: 05/12/2026, Asia/Saigon.

## Graduation Release — chốt phạm vi phát triển

- Baseline `b3712b1c`, nhánh `ui/antigravity-final-redesign`. Giữ nguyên UI/research/dataset/DB/models/results/policy; không train, replay/tune Official Test hoặc đóng findings. Không mở Phase14, push hay merge.
- Release kiểm mới44 UI tests và7 CLI regressions đạt; Playwright sáu trang1440/45 actions/12 CSV khớp SQL, DB integrity/FK và372 artifact hashes đạt;16 configurations đối chiếu số học, maxdiff4,55e−13. Bốn Mermaid parse/render local; ảnh sáu trang đã xem.
- Snapshot336 của baseline giữ nguyên XML/collection/source match; không nói vừa chạy full suite mới. Root vẫn333 pass/2 fail/1 error do20-vs18 reference; giữ UI design assets tại chỗ vì liên quan evidence/tools. Không sửa/nới guard/tests/manifests. `docs/release/TEST_PROFILES.md` chuẩn hóa lệnh acceptance.
- Hồ sơ mới `reports/final_release/20261204_b3712b1c/`; manual/offline/demo/checklist tại `docs/release/`. Inventory byte/SHA đề xuất bản demo gọn, không mang cache/.git/venv/QA copies; không xóa nghiên cứu/evidence. Chưa đóng gói public raw/PDF khi thiếu căn cứ quyền phân phối trọn bộ; chưa chứng nhận cài sạch/wheelhouse offline.
- `reports/thesis_release/20261204/` là phiên bản tài liệu cập nhật riêng với nguồn, scope metrics, năm đại diện/cả16 kết quả, sơ đồ và ảnh; mọi bản nghiên cứu gốc giữ nguyên. Chuẩn bị máy bảo vệ/GVHD/dàn trang và các findings khoa học vẫn là việc còn lại. Xem RELEASE_REPORT/QA_REPORT và HANDOVER; không suy UI acceptance thành đủ điều kiện bảo vệ vô điều kiện.

V1 qua Phase0–12 được bảo toàn; Phase13 audit ban đầu có Independent Review PARTIAL PASS. Phase13.1 khắc phục công cụ trong namespace mới, bản chốt schema13.1.1 đạt PASS trong phạm vi remediation. Trên nhánh riêng `ui/enterprise-dashboard-redesign`, **UI Redesign V2 (VN2 Intelligence — Enterprise Inventory Intelligence Dashboard)** đã hoàn tất nâng cấp giao diện cho toàn bộ 12 trang Streamlit từ kết quả V1 đã khóa, không thay đổi dữ liệu gốc, mô hình, simulator hay Official Test; nghiên cứu V2 (Phase 14–20) vẫn giữ nguyên trạng thái chưa triển khai.

## Tiếp quản Antigravity — 04/12/2026

- Trên nhánh `ui/antigravity-final-redesign`, base WIP `0a0e51ff` sau `52bd176d`; workspace sạch trước sửa. Giữ shell/logo/menu/filter ngang và sáu trang, không xây lại hoặc đổi kiến trúc/ML. Chỉ sửa có mục tiêu bốn file presentation/component/CSS; entry và launcher giữ nguyên.
- Đã sửa alt rỗng, header 60px, nhãn scope/date theo rows, placeholder/reset/date state, actual thiếu khác 0, metric grid, phục hồi projected inventory/lead-time loss và giải thích policy. Không đổi số liệu nguồn, model hoặc kết quả thực nghiệm.
- Trước sửa 39 UI tests đạt. Lượt live sau date-state fix 44 UI tests đạt; full336 tests cuối trong snapshot reference V1 đạt 0 fail/error/skip, 3 warnings V1, pytest 387,65 giây/subprocess 398,16 giây, copy guard/source change check exit0. Không sửa legacy tests hoặc frozen guard.
- Full trực tiếp root ghi 333 pass, 2 fail, 1 error do thêm hai design files dưới reference/ui (20 vs 18 của manifest). Giữ nguyên kết quả thất bại và cung cấp runner snapshot độc lập; không trình bày kết quả snapshot như root đã pass. Lượt snapshot đầu 336 pass nhưng runner copy gate từ chối vì harness QA đang chỉnh; lượt cuối đã chốt không còn thay đổi.
- Playwright Chrome 18 tổ hợp desktop (1280/1440/1920), 45 plot instances có data, 45 thao tác và 12 CSV tải thật đạt; có click dòng sản phẩm182, legend, dates/reset, đủ5 forecast models, sort/tab16, inventory, policies/What-if form/help. Browser nâng cao EDA/distribution/segmentation/checksum đạt riêng. HTTP21 đạt, đã xem ảnh thật sáu trang và đối chiếu HTML.
- SHA2.437 protected files, đối chiếu cả baseline retail2.113/Antigravity186, SQL16 configs/CSV599, database quick_check/SHA giữ nguyên. Không sửa research source/artifacts/thesis hoặc đóng19 findings, không train/tune nghiên cứu hoặc tạo Official decisions mới, không merge/push. `HANDOVER.md`, manual và QA mới ở `reports/antigravity_redesign/takeover_20261204/`. Cài sạch, accessibility/public security, mobile và cold deep link vẫn chưa chứng nhận trong lượt này.

## Retail Analytics Redesign — 04/12/2026

- Nhánh riêng `ui/retail-redesign-20261204`, base `c443cbba`, workspace sạch trước sửa. Đã đọc và render file HTML preview người dùng chỉ ở Downloads; lưu nguyên bản/SHA, chỉ dùng bố cục, không dùng dữ liệu minh họa.
- Hoàn thiện shell sáu trang: thanh workspace trắng, menu ba nhóm, navy/slate/cards; tổ chức lại KPI, chart grid, tra cứu, panel metric cạnh forecast và giải thích đơn trước bảng. Actual/forecast tổng quan dùng một horizon, H3 mặc định phủ score tuần 3–8; không đếm trùng actual hoặc tự điền thiếu.
- Lượt full suite sau đối chiếu preview **331 pass, 0 failure/error/skip**, 3 cảnh báo V1; pytest 230,02 giây, subprocess 233,04 giây, source hashes không đổi trong khi chạy. Có 39 kiểm thử UI riêng đạt, gồm 9 regression mới; collection đủ 331 ID duy nhất. Mypy 7 file và pip check đạt.
- Chrome sáu trang × ba viewport 1280/1440/1920 đạt, không JS error/tràn ngang toàn trang; ảnh đầu/giữa trang và click chọn thực đúng SKU 182. Đã xem ảnh thật cả sáu trang. HTTP21 thao tác/CSV599 đạt; SQL/NumPy đối soát 16 cấu hình và snapshot 2.113 file giữ nguyên SHA, không thay nghiên cứu/DB/Official hoặc thesis.
- Hướng dẫn `docs/RETAIL_REDESIGN_GUIDE.md`, design system cùng thư mục docs; bằng chứng mới `reports/retail_redesign/20261204/`. Launcher giữ `graduation_app.py`; Enterprise 12 trang lưu đối chiếu. Không train/tune nghiên cứu hoặc ra quyết định Official mới, không đóng 19 findings gốc, không merge/push. Chưa chứng nhận cài sạch, accessibility, bảo mật public hoặc khắc phục cold deep link; dùng URL gốc → sidebar.

## Graduation Final — 03/12/2026

- Nhánh `graduation/ml-simplified-final` kế thừa commit remote người dùng `a010896b`, là một commit tài liệu sau baseline UI `5917b159`; đã đối chiếu GitHub/fetch, không reset hoặc force push. Chốt LightGBM/CatBoost, Official/MA26/Croston và năm đại diện EXP01/02/03/06S/05S; giữ đủ 16 cấu hình và nâng cao.
- Không refactor production hoặc đổi website. Snapshot 2.045 file, bảo toàn 2.040 file ngoài năm tài liệu được phép sửa, gồm 55 file UI/theme/launcher. Model/data/feature/simulator/policy/DB/results và evidence cũ giữ nguyên SHA; 12 bảng/135 bindings Phase12 vẫn hợp lệ.
- Kiểm mới 165 bundles, 192 metric cells historical, 546.288 baseline OOF +751.146 forecasting/quantile rows; tái suy luận 3.594 forecast đại diện sai khác 0. Tái tính 14.376 đơn Order-up-to và parity 16 bộ đơn cũ; không tạo Official decisions hoặc training nghiên cứu mới.
- Full suite cuối **322 pass, 0 failure/error/skip**, 3 cảnh báo V1; pytest 203,16 giây. HTTP21 thao tác/CSV599 cặp đạt; Chrome sáu trang × hai viewport, chọn dòng thực đúng. Mypy hai công cụ mới và pip check đạt. Các lỗi helper/render được giữ riêng và đã có regression.
- Bản thảo rút gọn bảy chương riêng với 55 bindings, 7 bảng/3 hình nguồn thật; thêm scope, kiến trúc dễ đọc, giải thích sinh viên và hướng dẫn bảo vệ. Bản nghiên cứu gốc không ghi đè; phân biệt historical/Official pooled/dashboard score window/what-if và công khai ML chưa vượt mọi baseline.
- Nguồn bàn giao `reports/graduation_final/`, bản hiện hành `reports/thesis/GRADUATION_REPORT_DRAFT.md`. Còn mẫu trường, hồ sơ hành chính, dàn trang/slide nộp, GVHD duyệt và rehearsal. Giữ giới hạn cold deep-link và nghiên cứu V1; không tự chấm điểm/sẵn sàng bảo vệ, không Phase14–20, merge main hoặc push.

## Retail Analytics 1.1 — 03/12/2026

- Nhánh riêng `ui/retail-analytics-upgrade`, base `376bc6d3`, workspace sạch khi bắt đầu. Nâng sáu trang hiện có: đối chiếu Benchmark theo cấu hình đang xem, top sản phẩm/tổng lượng bán, tooltip metric, highlight từng mục tiêu, chi phí tồn kho thành phần và lọc Orders > 0. Giữ Enterprise 12 trang, không huấn luyện/research mới.
- Full suite cuối **316 pass, 0 failure/error/skip**, 3 cảnh báo V1; pytest 237,20 giây. Type check 5 file đạt, HTTP 21 thao tác đạt. Chrome 30 tổ hợp trang/viewport đạt không JS error/tràn ngang; 12 desktop kiểm thêm trạng thái render/bộ lọc và ảnh thật. Chọn dòng thực giải thích đúng SKU 182.
- Bảo toàn **683 checksum** (538 tài sản nghiên cứu +145 bằng chứng UI trước); SQL/NumPy đối soát 16 cấu hình, sai khác metric tối đa 8,88e-16 và cost 9,09e-13 EUR. CSV đủ 599 cặp, đúng số lượng/thứ tự. Không thay nghiên cứu, Official Test, DB hoặc 19 findings gốc.
- Không gắn nhãn phương pháp đề xuất chỉ từ thứ hạng test; tiết kiệm và fill rate được báo riêng trên cùng phạm vi. Runtime replay có cảnh báo cache/phạm vi; không công bố tăng tốc từ các lượt chụp. Còn giới hạn cold deep-link `/compare` trên server/profile mới: demo bằng URL gốc/launcher và sidebar; chưa chứng nhận cài sạch, accessibility hoặc bảo mật toàn diện.
- Tài liệu hiện hành `docs/RETAIL_ANALYTICS_GUIDE.md`; kế hoạch, báo cáo triển khai/QA và ảnh/logs theo run `reports/retail_analytics/20261203_upgrade/`. Giữ mọi lỗi harness trung gian. Không merge/push, dừng trong phạm vi UI.

## Professional Graduation Edition — 03/12/2026

- Nhánh riêng `ui/professional-graduation-edition` từ `a170dd4e`, workspace sạch trước sửa. Giữ 6 trang Graduation và 12 trang Enterprise; `run_dashboard.bat` nay mở đúng `dashboard/graduation_app.py`. Không merge/push hoặc triển khai Phase 14–18.
- Hoàn thiện logo, sidebar, header, bộ lọc/reset, thẻ KPI, định dạng tiếng Việt, Plotly, nhận xét và bảng trạng thái. Dự báo có H1–H3/lookback; so sánh có tab 5/16 cấu hình; tồn kho có forecast tại snapshot; đặt hàng có chọn dòng và giải thích. Các mục nâng cao tải khi mở; không tạo KPI giả hoặc huấn luyện mới.
- Full suite cuối **307 pass, 0 failure/error/skip**, 3 cảnh báo V1; pytest 338,61 giây. HTTP đạt 16 kiểm tra/CSV 200; Chrome kiểm 30 tổ hợp trang/kích thước ở 5 độ phân giải, không lỗi JavaScript hoặc tràn ngang toàn trang. Click dòng thứ hai hiển thị đúng SKU 182. Đã xem các ảnh desktop và ảnh chọn dòng; tablet/mobile kiểm DOM và lưu ảnh.
- **538 file đã khóa giữ nguyên SHA-256**; database, models, dữ liệu gốc, results, src và configs không đổi. CSV đủ 599 cặp, đúng số lượng và thứ tự template. Đối soát 16 cấu hình bằng SQL/NumPy: sai khác metric tối đa 8,88e-16, chi phí/fill rate bằng 0. Giữ nguyên 19 findings nghiên cứu gốc.
- Đo tổng chờ 30 trang trước/sau: 167,60/108,98 giây trong cùng harness, server/profile mới. Chỉ một lượt mỗi bản, cache OS/nhiệt độ chưa kiểm soát; không quy toàn bộ chênh lệch cho code hoặc khẳng định tăng tốc tổng quát. Lượt chịu tải đồng thời lưu riêng, không dùng so sánh.
- Tài liệu: `docs/UI_DESIGN_SYSTEM.md`, `docs/USER_MANUAL_GRADUATION.md`, cập nhật `GRADUATION_EDITION.md`; báo cáo triển khai/QA và ảnh trước/sau ở `reports/graduation_ui/`. Chưa kiểm chứng cài sạch, bảo mật triển khai công khai, accessibility toàn diện hoặc diễn tập bảo vệ với sinh viên. Dừng tại phạm vi UI được yêu cầu.

## Graduation Edition (`ui/graduation-edition`), 02/12/2026

- Phiên bản giao diện đơn giản hóa đã hoàn thành trên nhánh riêng từ UI mới nhất `36a8658d`; entry `dashboard/graduation_app.py` có6trang: Tổng quan, Phân tích dữ liệu, Dự báo, So sánh, Tồn kho, Đặt hàng. Giữ nguyên `dashboard/app.py`/12views Enterprise và toàn bộ tests cũ để rollback; không thay nghiên cứu V1 hoặc triển khai Phase14–18.
- Chỉ3filters chung store/product/time; modelpicker chính giới hạn5cấu hình đại diện do người dùng chỉ định. Toàn bộ16kết quả, SBC/ABC–XYZ/checksums, SHAP/importance, policies khác và Historical What-if giữ trong mục mở rộng hoặc Enterprise. Overview chỉ4KPI; dữ liệu mô phỏng có nhãn rõ; không KPIhardcode/random/train mới.
- Tái sử dụng SQLite/services/components/exporter hiện có. Query wrapper mới đồng bộ cost và accuracy theo scoring window3–8; forecast origin phải có đủ H1–H3; Order-up-to là mặc định, trace đối chiếu đơn đã lưu; CSV luôn đủ toàn bộ template dù đang lọc bảng.
- Full suite `acceptance_03`: **301pass/0failure/error/skip**,3warnings V1; sau bước cuối Việt hóa legend chạy lại15UItests đều đạt. RealHTTP6trang ready, CSVHTTP200; Chrome6pages×2viewports (1440×900/390×844),0JSerror/overflow,12captures có chờ Plotly render. Đã mở ảnh kiểm tra trực quan, không chỉ tin DOM checks.
- Frozen536files reference/models/results/DB/src/configs/scripts SHA trước/sau không đổi; CSV599rows và quantities/template order được đối chiếu DB. Không sửa simulator/policies/models/Official Test/database, không chọn tham số bằng test, không push/merge. Các intermediate errors/checks được giữ và giải thích, không dùng packet CLIexit1 làm nghiệm thu.
- Hướng dẫn chạy/demo3–5phút/mapping12→6/giới hạn: `docs/GRADUATION_EDITION.md`. Evidence: `reports/graduation_edition/20261202_graduation/`, đặc biệt `acceptance_03`, `localized_ui_tests.xml`, `visual_localized`, `final_verification.json`. Đây là thay UI, không đóng19findings nghiên cứu hoặc khẳng định sẵn sàng bảo vệ/production.

## UI Redesign V2 — Enterprise Dashboard (`ui/enterprise-dashboard-redesign`), 02/12/2026

- Nhánh cô lập `ui/enterprise-dashboard-redesign` (tách từ `v2/phase13-independent-audit` tại `8617f0d8`, không merge vào `main` và không push). Run bằng chứng: `reports/ui_redesign/20261202T094009_ui_v2/`.
- **Design System & App Shell**: Cấu hình `.streamlit/config.toml` (Deep Navy `#0F172A` sidebar, Primary `#2563EB`, Canvas `#F1F5F9`, Card `#FFFFFF`), bộ tokens/theme/Plotly tại `dashboard/styles/`, logo vector SVG tại `dashboard/assets/`, 10 module component tái sử dụng tại `dashboard/components/` và `Global Filter Bar` cố định đầu workspace có Popover `Phân khúc` (ProductGroup, ABC–XYZ, SBC) + Reset Filters giữ session state xuyên 12 trang.
- **Business Insights Engine & Tối ưu SQL**: Tạo `dashboard/services/insights.py` (rule-based insights hoàn toàn từ dữ liệu thực, công khai đánh đổi Cost–Service), mở rộng `dashboard/services/decisions.py` (`RISK_LEVEL_RULES` heuristic & decision trace theo công thức từng policy) và đẩy các truy vấn tổng hợp/lọc trong `dashboard/services/data.py` xuống SQLite sẵn có.
- **Nâng cấp 12 trang (`dashboard/pages/views/`)**: Toàn bộ 12 trang (`overview`..`export`) được nâng cấp phân cấp KPI, biểu đồ Plotly chuẩn hóa (tăng từ 13 lên 34 biểu đồ trên `1440×900`), `DataTable` chuẩn `st.column_config`, tải CSV và ghi rõ `V2 Pending` cho các tính năng V2 chưa triển khai.
- **Kiểm chứng sau chỉnh sửa cuối**: `mypy dashboard` đạt 0 lỗi / 37 tệp; full `pytest` đạt **225 passed, 0 failed, 0 skipped** (`204,28s`, gồm 7 test mới trong `tests/test_ui_redesign.py`); `scripts/smoke_dashboard.py` đạt **28/28 checks / 12 trang / 6 lượt tải HTTP 200**; Chrome headless đa màn hình (`1440×900`, `1920×1080`, `1366×768`, `768×1024`, `390×844`) đạt **0 lỗi JS, 0 tràn khung ngang**, giảm tổng thời gian tải 12 trang từ `77,463s` xuống `66,972s` (`-13,5%`); xác thực SHA-256 `reference/`, `database/vn2.sqlite3` và `models/phase6/*.joblib` trùng khớp 100% `baseline_hashes.json`.
- **Kiểm toán đối nghịch UI/UX & QA (Vòng 2, `02/12/2026`)**: Rà soát độc lập toàn bộ 16 tiêu chí, phát hiện và khắc phục triệt để 0 Critical, 4 High (`inventory` empty pipeline chart, `policies`/`compare` scatter label overlap qua `prepare_scatter_labels`, `quality` subtitle động theo filter, `whatif` neutral delta khi `Δ=0`), 5 Medium (`1366×768` filter labels, equal-height `InsightCard`, `orders` table-to-trace selection & `<br>` ticks, Việt hóa nhãn `failure_cases`/`file_inventory`, `explore`/`demand` edge cases) và 3 Low. Sau sửa lỗi cuối: `mypy dashboard` đạt 0 lỗi / 37 tệp; full `pytest` đạt **227 passed, 0 failed, 0 skipped** (`215,16s`); `scripts/smoke_dashboard.py` đạt **28/28 checks**; Chrome CDP (`1440×900`, `1366×768`, `1920×1080`, `whatif` submit) đạt **0 lỗi JS / `0` clipped / `52,410s` tải 12 trang**; đối soát số liệu với raw SQLite & Official CSV lệch tối đa `9.09e-13` (cost) và `4.44e-16` (MAE), `0` sai khác trên 8 bộ `PurchaseOrders`. Bằng chứng: `reports/ui_review/20261202_adversarial_audit/` và `docs/UI_UX_QA_ADVERSARIAL_REVIEW_REPORT.md`.
- **Tài liệu mới**: `docs/DESIGN_SYSTEM.md`, `docs/UI_UX_DESIGN_SPECIFICATION.md`, `docs/USER_MANUAL_UI_V2.md`, `docs/DASHBOARD_REDESIGN_REPORT.md`, `docs/UI_UX_QA_ADVERSARIAL_REVIEW_REPORT.md` và `reports/ui_redesign/20261202T094009_ui_v2/{visual_review.md,test_results.xml,performance_report.json,after_audit.json,artifact_manifest.json}`.

## Phase13.1 — Audit Remediation, 02/12/2026

- Bản chốt `reports/phase13_remediation/20261202T001451_e6be96ffe46e4ef0b5de0e78fa1f03d4/`, schema13.1.1: **PASS** cho công cụ audit; không dùng gate cũ làm bằng chứng thay thế.
- Chạy thật **59 regression tests** và **277 full-suite tests** (218 V1 +59 mới), 0 failure/error/skip; full suite có3 warnings V1. Collection-only/execution collection/XML khớp, execution records/exit codes và stored gate nhất quán.
- IR13-001..004 được khắc phục cho workflow mới: strict evidence validator, filesystem+Git inventories, run reservations/staging/write-once/direct API guards/failure manifests, dynamic severity reporting. Hai candidate schema13.1 được giữ nguyên; metadata consistency probes bổ sung phát hiện khoảng trống và dẫn đến schema13.1.1, không che kết quả trung gian.
- SHA checkpoint 1.138 tệp trước sửa `00bb35f4ff53cbeaf8c55318936d767c99a8b6d04c5d9077229fdbaa002a76a7`. Baseline V1/Phase13/initial Independent Review/model/results/DB/reference được kiểm nguyên vẹn; chỉ hai root docs được thay đổi có chủ đích. Run/closure mới chứa logs, XML, manifests và checksums; không sửa acceptance_gate.json hoặc manifests cũ.
- Giữ nguyên 19 findings gốc, gồm6 High còn owner/containment ở Phase14–20. Không gọi nguyên bản legacy helper đã frozen để ghi lại evidence, không train V2/HPO, không new Official decisions, không merge main/push.
- Amendment `docs/V2_EXPERIMENT_PROTOCOL_AMENDMENT_13_1.md` làm rõ matched38origins/H1–H3 và40demand weeks, tail155–156, nested selection/state/feasibility; đây là design/arithmetic checks, chưa phải thực nghiệm V2.
- Chi tiết: `docs/PHASE13_1_REMEDIATION.md`, `docs/PHASE13_1_COMPLETION_REPORT.md`, `reports/phase13_remediation/README.md`. Chờ người dùng review và cho phép Phase14; readiness của toàn dự án và các research High không được đổi thành PASS chỉ vì gate tooling đạt.

## Independent review Phase13 — 01/12/2026

Kết luận mới: **PARTIAL PASS** trên commit `889878c7`. Các số liệu/tests/artifacts hiện tại được xác minh lại, nhưng gate/helper audit chưa đủ chắc để nghiệm thu vô điều kiện. Gate PASS 12/12 bên dưới là kết quả lịch sử của công cụ cũ, không thay thế kết luận independent review.

- Chạy lại 218 tests: 0 failure/error/skip, 3 warnings; provenance/research/same-order parity workers exit 0. Đối chiếu 58 tệp audit, 8 tài liệu và SHA từng member của ZIP 1.051 tệp đều khớp. Không có tệp đã tồn tại thay đổi trong lúc checks chạy.
- Findings mới của review: **0 Critical, 0 High, 3 Medium, 1 Low**. Gate chấp nhận metadata rỗng/XML hỏng; bỏ sót untracked source additions; helpers có thể ghi đè evidence; header severity counts ghi cứng. Tái hiện hoàn toàn trong sandbox, không sửa evidence Phase13 hoặc research artifacts.
- Không đóng 19 findings gốc; 6 High đã công bố vẫn open/contained. Không có bằng chứng mới yêu cầu sửa model hoặc chạy lại Official Test. Cần validator/helper phiên bản mới và negative-control regression tests trước khi dựa vào gate tự động để nghiệm thu tiếp.
- Báo cáo: `reports/independent_review/phase13/independent_review.md`; bằng chứng/method/commands: `evidence.json`, `helper_probes.json`, `findings.json`, `tests.xml` và logs cùng thư mục. Review này không fresh clean-retrain, browser visual, realserver API smoke hoặc CVE audit; giữ dừng trước Phase14.

## Kết quả Phase13 — Independent Project Audit

- Baseline hiện tại là commit người dùng `4083d592b0efb1a8741c2831eaef6be66b7e1a00` trên main, mới hơn Phase12. Commit này track reference/notebooks/reports và chỉnh .gitignore, không đổi core nghiên cứu. Đã tạo tag local `v1-freeze-20261201` và nhánh `v2/phase13-independent-audit`; không push/force/changevisibility. GitHub connector xác nhận repo Private, chưa fetch remotecommit hoặc chứng nhận đủ asset ở remote.
- Snapshot SHA/size/trackedness của1.051tệp V1 và local ZIP114,18MiB/CRCpass; SHA archive `eb84a7676197c9f62e6a52067b7c5f2318294e8b64668bcf34e077350ed3b195`. Có UIconfig checksum/copy addendum và Git tag để recover. Loại venv/cache/oldQA sandbox; chưa fullrestore/cleanretrain từZIP trongPhase13.
- Fresh Data Audit13CSV đạt11checks:67stores/297products/599pairs/157weeks/94.043observations. Missing0,zero40.614,False10.517,zero+True30.097; parquet mới trong audit folder byte-identical bản gốc. Không ghi đè data/processed.
- Fresh fullpytest **218pass/0failure/0error/0skip**,3warnings cũ; mypy28sources đạt, realserver28interactions/6downloads,12pages AppTest. FullQA368,92s. Không browservisual/responsive rerun; không tạo cleanenv/train thực nghiệm mới ởPhase13.
- Fresh OOF/cutoff/metric audit:546.288baseline+751.146ML/quantile rows,165bundles,192metricchecks maxdiff0. Same-order parity16sets/0cellmismatch,96V1orders/journal/manifest hợp lệ; DBintegrityok/FK0/372artifacthashes/818metricprovenance vàfactvalues khớp. OfficialscoreV1 vẫn benchmark4.334,0/Croston4.012,4/LGBMmaskscale4.065,0EUR; chỉ diagnostic/scorer trên đơn cũ, không new Official decisions hoặc V2selection.
- Đọc/staticparse330tệp V1,Notebook3/20codecells schema/syntax đạt; thesis12tables/135bindings/7chapters/60questions khớp. Probe nhỏ isolated tái hiện CatBoostconstant reject,ADIv1missing1,8 vsreferenceNaN vàlegacyjournalmissingorders accepted/strictguardreject. Các fixture là contracttest, không data thay thế hay V2experiment.
- Finding register **19mục:0Critical được xác minh/6High/10Medium/3Low**; có file/line/sourcehash/evidence/reproduce/impact/fix/acceptance/owner/containment. High còn mở: partialconfig,legacyimport,writeoverwrite,servicegap,prior test exposure vàasset handover. Không đánh đồng chúng với V1score sai; không claim không có mọi lỗi vì tests pass.
- Đủ docs PHASE13_AUDIT,V2_RESEARCH_PLAN,V2_EXPERIMENT_PROTOCOL,V2_ACCEPTANCE_CRITERIA,V2_IMPLEMENTATION_ROADMAP và reports/phase13/audit_findings.json/baseline_snapshot.json. Bổ sungcompletion/knownissues/evidence/checks/finalgate. V2protocol đề xuất nestedstage trướcpolicy-inner window,freeze outerblocks,cost/service/empiricalPareto vàresourcepilot; toàn bộ V2metrics PENDING,không gọi kế hoạch là implementation.
- Máy4cores/8threads,RAM~15,85GiB visible/free~7GiB,diskfree~51,6GiB tại capture; HPOpilot chưa đo. Đề xuất workers1/threads2 vàbudget khóa sau training-onlypilot trướcouter,không fullCartesian hoặc giảmSKU để tiếtkiệm.

### Acceptance Gate sau Phase13

**PASS cho phạm vi audit Phase13** khi finalgate đủ12điều kiện; **V2 chưa bắt đầu**, các High vẫn open/contained với ownerphase/gate. Source/config/tests/dashboard/reference/data/models/results/DB và reportsV1 không đổi; chỉ PROJECT_STATUS/CHANGELOG cập nhật có snapshot trước và diff rõ. Xem `docs/PHASE13_COMPLETION_REPORT.md`, `docs/V2_KNOWN_ISSUES.md` và `reports/phase13/acceptance_gate.json`.

Dừng trướcPhase14. Chờ người dùng kiểm tra Acceptance Gate; không tự chạy Phase14–20, không tune bằngOfficialTest cũ, không tự dựng metrics/servicefeasibility hoặc công khai repo.

## Kết quả Phase 12

- Đọc/static parse source dự án và đối chiếu protocols, EDA, model cards, experiment/QA artifacts; inventory/hash tại `reports/thesis/source_read_inventory.json`. Reference/raw/model/DB/canonical results giữ nguyên SHA trước/sau, canonical manifest vẫn hợp lệ.
- Tạo `reports/thesis/` với front matter, 7 chương riêng và `THESIS_FULL.md`, từ điển thuật ngữ, 5 RQ có kết luận–bằng chứng–giới hạn, bibliography APA7 tạm thời và BibTeX. Có phụ lục Data Dictionary đầy đủ, schema SQL, evidence và báo cáo hoàn thành. Chưa có template trường hoặc thông tin hành chính; ghi CHƯA CUNG CẤP thay vì điền giả.
- Dùng 13 nguồn đã xác minh: trang proceedings/author textbook/organizer/official docs/arXiv, metadata DOI qua Crossref; không bịa citation, không nhầm upload date với publication year. Các nguồn publisher403 chỉ ghi mức truy cập thật, không nhận đã đọc paywall full text; winner report là tham khảo, không tái lập nguyên giải pháp hoặc sao chép kết quả.
- 22 bảng có số/tựa/nguồn trong các chương, gồm 12 bảng định lượng trích trực tiếp artifacts; 20 hình/sơ đồ gồm 10 PNG copy đúng bytes và 10 Mermaid (9 nguồn Phase9 + kiến trúc hiện tại tổng hợp). Có danh mục bảng/hình. Chưa render Mermaid/DOCX/PDF/deck hoặc kiểm tra dàn trang trường.
- Lập 72 facts/135 bindings với source selector/hash; independent checker đối chiếu ledger values, percent/rounding, table values/support, captions/links/citations/RQ, protocol và planned speech timeline. `scripts/build_thesis_evidence.py` + `scripts/verify_thesis.py` đã chạy; final **12/12 nhóm kiểm tra đạt**. Lần đầu fail pivot-axis metadata/self-report link được giữ ở VALIDATION.initial và sửa verifier, không sửa dữ liệu.
- Tạo đủ 7 tài liệu defense: 60 câu hỏi–trả lời, giải thích thuật toán, demo, dàn ý12slide, script ngân sách15phút, contributions và checklist. Timeline900giây liền mạch được kiểm tra, **chưa đo thời gian nói thực/rehearsal**. Không dựng PPTX hay giả xác nhận GVHD.
- Bản thảo báo đúng Croston cost4.012,4EUR/giảm7,4204% nhưng fill giảm9,4618điểm%; ML không thắng mọi baseline/metric; scaling/masking không cải thiện đồng nhất. Công khai prior test exposure/technicalrerun; weighting/imputation cócode/tests nhưng chưa thí nghiệm chính tương đương, MonteCarlo chưa triển khai.
- Phase12 chỉ biên soạn và document-validation; không chạy lại toànpytest, train hoặc Official Test decisions. Số218tests/cleanretrain trong bản thảo là evidence Phase11 có dẫn nguồn, không giả là lần chạy mới. Các claim ngữ nghĩa/lý thuyết vẫn cần GVHD rà soát, không gọi regex/tablechecks là kiểm toán khoa học hoàn chỉnh.

### Công việc còn lại sau Phase 12

Đọc `reports/thesis/COMPLETION_REPORT.md` và `docs/FINAL_CHECKLIST.md`: cung cấp mẫu/rubric/thông tin cá nhân, chốt tên đề tài/APA hay chuẩn trường; duyệt nội dung và quy định công cụ hỗ trợ; dàn trang bản nộp, dựng slide, rehearsal có đo thời gian, chuẩn bị máy demo/asset bundle/quyền phân phối và xác nhận GVHD. Các giới hạn nghiên cứu/legacy Phase11 không tự biến mất sau viết báo cáo. Dừng sau Phase12, không tự mở thí nghiệm hoặc sửa số liệu để nâng kết quả.

## Kết quả Phase 11

- Review 25 lĩnh vực, thêm `src/qa.py`, boundary import an toàn, feature panel v2 cho missing ADI; sửa empty-filter crash và ghi đúng provenance rolling OOF của importance/SHAP trên UI. Không thay source frozen, core importer v1, raw/model/DB/canonical results.
- Phân loại 10 findings: 0 Critical được xác minh, 2 High (journal thiếu completeness và knobs YAML bị bỏ qua), 5 Medium, 3 Low. High đã chặn ở QA/sandbox/supported import CLI; legacy internals vẫn có giới hạn, không gọi là sửa hoàn toàn mọi API. Global CatBoost constant target chưa có fallback; v1 missing ADI không dùng cho nguồn missing mới mà chưa xử lý contract.
- Full suite **218 passed / 0 failed / 0 skipped**, 3 warnings legacy, ở cả venv dự án và clean venv. Có 15 regression tests mới, mypy 28 source đạt. Runner cuối `reports/qa/runs/20261127T201826_f517e27d/` tất cả bước pass, tổng407,53 giây; lần trước fail mypy của mã QA mới được giữ và giải thích.
- Real server Streamlit: 28 interactions và 6 HTTP downloads đạt; AppTest kiểm tra empty selection, missing model và chưa có experiments. Không chạy lại kiểm tra trực quan browser Phase11; bằng chứng browser thuộc Phase10.
- Đối soát 1.297.434 OOF rows, 192 forecast metric checks, training eligibility của165 bundles; thêm36 pinball/coverage checks và68.286 quantile vectors ordered. Toàn599cặp được bảo toàn; v1/v2 complete-data features bằng nhau ở4raw/mask×scale configs.
- Parity replay16bộ đơn cũ/96CSV: 47.920cells/bộ,0mismatch, costtolerance1e−9; không tạo order mới. DB integrityok/FK0,372artifacthashes và raw/factvalues khớp,818metrics đối chiếu nguồn. Supported import CLI reuse thật pass136,85giây, không thêm/sửa dữ liệu.
- Clean Windows Python3.11.9 venv không system-site-packages cài thật với constraints, pipcheck đạt. Git archive+verified frozen source overlay+supplied reference bundle chạy Data Audit/baseline/train/evaluate: 583,01giây,546.288baseline+751.146ML predictions khớp original,maxdiff0,selectedparams bằng nhau,2COMPLETEtrials/family. Không phải bareclone/offline/crossplatform/fullOfficialTest reproduction.
- Tạo README, requirements-runtime/qa, REPRODUCIBILITY_GUIDE, KNOWN_LIMITATIONS và bộ báo cáo `reports/qa/`. Notebook schema/syntax20cells đạt, không execute kernels lại. Local secret pattern scan không có hit, chưa CVE/pentest. Raw/model/DB/canonical artifact checksums trước/sau không đổi; DB SHA giữ `3d2c374a32bc3bdbdc9f774a4e68f63b20607a8f97d0356e8f8a60d3c3e5d4c7`.

### Giới hạn sau Phase 11

Xem `reports/qa/CODE_REVIEW.md` và `docs/KNOWN_LIMITATIONS.md`: frozen knobs/legacy import bypass, missing ADI v1, all-constant CatBoost, metadata Master không có effective dates, prior test exposure/aborted Phase8 run, chưa standalone asset distribution hoặc production security/concurrency. UI local research DSS; What-if historical riêng. Không có bằng chứng cần thay score hoặc rerun quyết định Official Test. Dừng sau Phase11, chỉ sang giai đoạn mới khi có yêu cầu.

## Kết quả Phase 10

- Tạo `dashboard/app.py`, 12 scripts dưới `dashboard/pages/views/`, components/services/styles/utils và `.streamlit/config.toml`. Native enterprise theme navy/trắng/xám/xanh lá, Plotly, shared run/store/product/date filters có session persistence, loading/empty/error states và KPI có đơn vị/công thức.
- Tổng quan đọc đúng dữ liệu thật (default benchmark4.334,0EUR, holding3.256,0/shortage1.078,0, fill89,7490%, 67stores/297products/599pairs). Không hardcode metrics; metrics/reduction tính theo cùng phạm vi. Historical/test/generated/simulated và dates/origins được phân biệt.
- Forecast H1–H3/actual/quantile khi có, metrics/importance/SHAP từ artifacts. Order trace as-of khớp submission trước xuất CSV full template; test8experiments ×2origins gồm EXP08N frozen flags. Không dùng realized future để dựng order, không tự tạo q artifact thiếu.
- What-if thực trên historical MA26, 26donor+26warm-up thích hợp L1–3; đủ controls holding/shortage/lead/safety/coverage/q/policy. Finite grid5candidate historical hoạt động; scope riêng, không global optimum hoặc ML interval calibrated, không thay official configuration.
- Full **203 tests pass, 0fail/skip**, 3 legacy deprecation warnings; 43test dashboard mới (26data/services+17AppTest). Mypy25dashboard sources không lỗi. Real localhost server **28 interactions pass**, kiểm tra giữ model/date/store/product qua pages, actual scenario/grid/checksum và 6HTTP downloads; VN2CSV599rows có SHA trùng file đơn gốc.
- Chrome local headless/profile riêng: 12desktop routes, 13screenshots (12desktop1512×1100 +overview mobile390×844); no observed Runtime JS exceptions, mobile width390 không tràn ngang. Đã xem ảnh thực các trang chính; không claim exhaustive cross-browser/a11y/user acceptance. Dev log giữ một Windows Proactor WinError10054 disconnect; không phải lỗi app/calculation, final server log không có application error.
- Database SHA vẫn `3d2c374a32bc3bdbdc9f774a4e68f63b20607a8f97d0356e8f8a60d3c3e5d4c7`, raw/model/original frozen inputs không đổi. Cache theo revision/TTL/bounded entries; readonly connections riêng mỗi query; frozen resource inference có lock, không fit khi filter. Thêm mypy dev tool/requirements-phase10-lock, giữ locks cũ.
- Hướng dẫn `docs/USER_MANUAL.md`, báo cáo `docs/PHASE10_REPORT.md`, XML/agent/download/browser/typecheck/integrity evidence trong `reports/dashboard/`. Đã dừng server AgentAPI8765/Chrome kiểm thử; config mặc định không bật AgentAPI. Chạy app: `.venv/Scripts/python.exe -m streamlit run dashboard/app.py`. Dừng Phase10, trước Phase11.

### Giới hạn Phase 10

App local/read-only research DSS, không auth/RBAC/ERP/gửi đơn thật hoặc public deployment. UI so sánh16official experiments đã lưu; What-if dùng MA26/empirical past uncertainty trên lịch sử, không final-model backcast, không tự tối ưu lại test. Global importance/SHAP không là local explanation từng SKU; quantile chỉ khi có artifact hoặc inference frozen có parity guard. Chỉ overview được kiểm tra mobile, chưa load/concurrency/HA/SLA production. Prior test exposure/technical rerun Phase8 vẫn công khai; không có kiểm thử khoa học độc lập mới.

## Kết quả Phase 9

- Tạo SRS tiếng Việt: bài toán/stakeholders/actors, 7 BR/13 FR/10 NFR và business rules/traceability; 7 use cases chi tiết; architecture/logical/physical database design. Có 9 Mermaid sources sửa được và README preview: use case, 2 activity, 2 sequence, DFD context/level1, architecture, ERD.
- Triển khai `src/database.py`, repositories observations/experiments/importer, `database/schema.sql`, CLI init/import/verify. SQLite 3.45.1, 22 STRICT tables/3 views, composite SP/context FKs, unique/index/checks, schema version/hash, WAL/timeout và atomic transaction. Không có auth/RBAC giả hoặc chức năng ERP.
- Database `database/vn2.sqlite3` đã nhập thật: 67 stores/297 products/599 cặp; 94.043 historical + 4.792 official observations mỗi bảng sales/flags; 599 source initial snapshots tách generated states. NULL/zero/False riêng; không sinh Cartesian product hoặc điền dữ liệu gốc.
- 35 runs =16 official +19 historical OOF; 29 model registry entries/165 model artifacts, 7 policy entries; 1.502.292 forecast rows, 76.672 states/results, 153.344 pipeline rows, 57.504 simulated order lines, 818 metric rows. Models final/rolling OOF, source/generated/simulated và business dates/record timestamps được phân biệt.
- Batch fingerprint `95e8cf60763568a0d7ac2aba624ad6576c5e33b45bb35e920889303b81ea506c`. Input 372 artifact hashes/reference trước-sau khớp. Đối soát từng khóa/value observations/official/OOF, raw initial/Master, pipeline/cumulative, 96 submission files/template order; tính lại 512 MAE/RMSE/WAPE/Bias, max difference 8,882e-16. Cost SQL benchmark vẫn 4.334 EUR, không phải lần chạy model/test mới.
- Full suite **160 tests pass, 0 fail/skip**, 3 deprecation warnings cũ; 18 database tests gồm expected arithmetic, constraints, cutoff/missing, idempotence và injected rollback. Read-only independent verifier đạt integrity_check=ok/FK violations=0; import lặp lại không thêm dòng.
- Import đầy đủ 205,69 giây; independent verification 56,85 giây; idempotence check 54,46 giây trên máy hiện tại. DB 702.697.472 bytes (~670,14 MiB), SHA-256 `3d2c374a32bc3bdbdc9f774a4e68f63b20607a8f97d0356e8f8a60d3c3e5d4c7`. Binary DB không commit; code/schema/report/checksum lưu riêng. Raw/model/frozen Phase8 inputs không đổi.
- Báo cáo `docs/PHASE9_REPORT.md`; chi tiết schema introspected/SQL CSV/audit/test XML tại `reports/database/`. Dừng sau Phase 9, trước Phase 10.

### Giới hạn Phase 9

SQLite là projection hậu nghiệm; training/runner hiện hữu vẫn đọc file artifacts, chưa dùng DB làm input. Phase7/ablation/sensitivity được catalogue, không gộp thành official facts; không bịa quantile artifact riêng cho EXP08N. Một local writer, không HA/login/RBAC/dashboard/API hoặc gửi đơn thật; direct SQL có thể bypass scientific API gate. Importer v1 giữ một immutable input snapshot, snapshot/options mới cần DB mới/migration rõ ràng; chưa incremental append. Mermaid đã có source/preview và kiểm tra tên ERD với SQL, chưa chạy renderer riêng. Không đổi các kết luận trade-off/prior exposure của Phase8.

## Kết quả Phase 8

- Protocol `docs/PHASE8_PROTOCOL.md` và 16 experiment được khóa trước chạy. Hyperparameters từ Phase 5–7 validation, seed 2026; snapshot Git `92b01fb2dc8498a37f4081a0a861b8d889f4abb6`. Manifest lưu môi trường, checksum source/config/raw/33 final model artifacts, selection evidence, Git dirty state và prior runs.
- Run hoàn chỉnh `20261127T195727_7863611b`, manifest SHA-256 `4cc0ccb72f540795f6dd13794a21f0126c00a9ee7b53b264c7cc312fe2c03f9b`. Sequential Week 1–8, chỉ đặt Week 1–6; 96 file đơn/hash được ghi trước reveal. Đủ 599 Store–Product, 76.672 inventory rows, 172.512 forecast rows; không loại SKU khó, không sửa raw hoặc refit/tune trên test.
- Official Benchmark score Week 3–8 **4.334,0 EUR**, setup Week 1–2 **913,8 EUR**. Croston + Order-up-to thấp nhất tập đã khóa: **4.012,4 EUR, giảm 7,4204%**, nhưng fill **80,2872% so 89,7490%**, giảm 9,4618 điểm phần trăm. Không thắng mọi chỉ tiêu hoặc global optimum.
- ML tốt nhất về cost: LightGBM mask+scaling **4.065,0 EUR, giảm 6,2067%**, fill 78,2712%; vẫn thua Croston. Mask/no-scale 4.853,6 EUR và quantile hybrid 4.750,6 EUR không vượt benchmark. Safety k=0 trùng policy cơ sở; không thay k sau score. EXP09 Monte Carlo không triển khai, không tạo kết quả giả.
- Full preflight **142 tests pass**, 3 deprecation warnings đã biết, 0 failure/skip; XML/hash giữ kèm run. Tất cả **16 official parity pass**, 0 ô SKU-week lệch, max sai số weekly cost 2,274e-13 EUR < 1e-9. Sau chạy verified frozen hashes, event-chain, order hashes, integer/nonnegative/conservation/lead-time/common demand, target alignment và support.
- Xuất bảng tất cả model/policy/week/horizon, forecast/quantile/inventory Parquet, SKU effects/failure cases, 9 biểu đồ chính, 16 sensitivity heatmaps, paired ablations, 5 historical stability blocks, runtime và validation JSON. Cost sensitivity giữ nguyên orders; lead-time 1/2/3 là historical MA26 với warm-up/pipeline phù hợp, không official score. Không bootstrap từng dòng độc lập; không claim significance.
- **Technical rerun công khai:** run `20261127T195213_368dcc4b` dừng sau reveal Week 1–3, partial Week 4 orders vì nhánh quantile EXP08N chưa che cờ mới. Chưa xem score khi sửa route/cache; thêm regression test rồi freeze run mới. Run cũ được giữ; 54 file primary orders đã ghi (trừ EXP08N) giống hoàn toàn, config/model hashes không đổi. Prior benchmark/audit/parity và lần chạy dở đã tiếp xúc test; không gọi run cuối là kiểm thử hoàn toàn chưa phơi lộ. Xem `technical_correction_audit.json`.
- Báo cáo tiếng Việt `docs/EXPERIMENT_RESULTS.md`, results trong `results/official_test/`, `results/ablation/`, `results/sensitivity/`; kiểm tra cuối `reports/final_experiments/20261127T195727_7863611b/VALIDATION.json`. Dừng Phase 8, không tự chuyển Phase 9.

### Giới hạn Phase 8

Test chỉ 8 tuần/6 tuần score, một seed, budget ML nhỏ, finite candidate grid; observed sales không phải true demand. Các stability folds đã có thể dùng trong selection, chỉ là diagnostic. Forecast error pooled và official cost khác phạm vi tuần; tương quan mô tả không nhân quả. Chi phí tốt hơn đi cùng mức phục vụ thấp hơn, nhạy với shortage penalty; không khẳng định triển khai thực tế hoặc phục hồi chính xác nhu cầu bị censoring.

## Kết quả Phase 7

- Chốt PHASE7_PROTOCOL và policy YAML trước chạy:22candidates/6families,20tuần tuning10/07–20/11/2023,20tuần evaluation27/11/2023–08/04/2024. Mỗi đoạn18decisions và2tailweeks nhận hàng; không fill OOF thiếu bằng future actual.
- Dùng OOF LightGBMraw/no-scale và quantile artifacts Phase6 đã hash. Forecast family cố định, không chọn lại bằng policy cost. Official Benchmark dùng hàm source nguyên bản trên past history/flags; không load/replay OfficialTest. Adapter normalize dtype để tương thích nullable data; source không đổi.
- Common initial snapshots từMA13 warmup26/46tuần chung, reset state trước evaluation cho tất cảpolicy; cùng599SKU, demand, leadtime2/review1/cost0,2/1/lostsales, không backorder. Policy evaluation là có điều kiện vì các tuần này đã xuất hiện trong EDA/ML, không gọi finaltest độc lập.
- Grid winners:WOS4;order-up-to3;safetyk0;projectedcoverage1,5/k0;quantileq0,9;benchmarkcoverage4. Selection JSON được lưu/hash trước evaluation, không đổi sau evaluation.
- Evaluation cost:Projected18.501,2EUR,Official18.623,0,order-up-to/safety18.571,2,quantile20.025,0,WOS21.201,6. Projected giảm0,654%cost nhưng fill78,83%so84,92%, giảm6,0868điểm%; không thắng toàn diện. Không gọi finite-grid winner là global optimum.
- Tạo src/policies/, optimization.py, order_explanation.py, YAML/scripts/tests; xuất335.440state rows/301.896decision explanations, SKU/patternmetrics, commonstate CSVs, trade-offPNG/SVG, manifests. Docs/INVENTORY_OPTIMIZATION.md giải thích công thức, lost-salesprojection, sourcebenchmark và ví dụ thực.
- Full139tests pass/0fail/0skip,3warnings legacy Phase6. Targeted10tests sau sửa traceNA cũng pass. Verify source/forecast/protocol hashes, shared demand/initial effects, conservation, trace Orders, receipt alignment và groupedcosts đã đạt. Không sửa dữ liệu gốc hay tham số sau evaluation.
- MonteCarlo tùy chọn chưa triển khai: cần protocol joint scenarios/residual availability và convergence riêng, không giả 3marginalquantiles xác định jointdistribution. Chưa có kết quả MC/globaloptimum.

### Giới hạn và điểm dừng Phase 7

Historical sales có censoring; cost dựa simulated state và finite horizon, không business truth hoặc official score. Official dùng forecast khác nên cost chênh không phải pure policy effect. Pattern service trade-offs đã ghi, không tune perSKU trên evaluation. Không có policy mới nào được chấm Official Test ở phase này; dừng chờ yêu cầu tiếp theo.

## Kết quả Phase 6

- Đọc protocol/features/baselines; khóa docs/PHASE6_PROTOCOL.md và configs/models/experiment.yaml trước chạy. Inner tuning2origins trong117tuần đầu,2trialsOptuna/family, seed2026/2threads/max80trees/earlystop10. Không tune trên40tuầnouterOOFhoặcOfficialTest.
- Triển khai forecasting/schema, modelsLightGBM/CatBoost/quantile, temporal model_training, registry và native SHAP. DirectH1–H3global, raw/mask×scalingon/offcho2families; quantile0,1/0,5/0,9raw/no-scale.
- Cachedvectorizedfeatures được testkhớpPhase4/futureperturbation. Trainorigins sampling4tuần, refit mỗi12OOForigins để giảm compute; đây là giới hạn so với baselineweeklyrefit. Categoricalvocab chỉtrain, numericmissingnative, target≤fitcutoff.
- Xuất751.146OOFrows, đủ599SKU×38origins×H1–H3/mỗi variant; không bỏSKUkhó.165bundlesgồm33finalmodels và132blockmodels. Finalfit lịch sử157tuần saukhóaparams, chưa predictOfficialTest.
- CatBoostmask+scaleMAE2,0189soSBA2,0355(cải thiệnpooled0,8127%); LightGBMraw+scale2,0590chưavượtSBA. H3CatBoostvẫnthuaSBA; SeasonalNaiveRMSE6,7989vẫnthấpnhất. Không khẳng định thắngmọimetric hoặc inventorycost.
- Quantilecrossing130/68.286vectors trước sửa,0sau rearrange. Pinball/coverage raw/corrected theoq/h đã xuất. Coverageq0,1≈36,8–37,9%chịu ảnh hưởng salesdiscrete/zero; chưa calibratedguarantee.
- Export27figures, importance/SHAPnativeH1trên256rows/variant, learningcurves, residual/worstcases/patternmetrics. SHAPadditivitypass, khôngcausal, khôngtune lại theoexplanations.
- Full129testspass/0fail/0skip,3deprecationwarnings. Source/rawhashkhớpPhase1, integrityOOF/cutoff/quantile/modelmetadata/artifactshashespass. ThêmOptuna5.1.0vàdependencies, pin requirements-phase6-lock.txt, giữlockgốc; khôngcầnshappackage.
- Kết quả results/forecasting/, modelmodels/phase6/, docs/MODEL_CARDS.mdvàML_RESULTS.md; scripts train/evaluate/verify; tests forecasting/inference. DừngPhase7chờyêucầu.

### Giới hạn Phase 6

Pilot2trials/family, mộtseed, tốiđa80trees, trainorigins thưa/refit12tuần, masking lọc nhãnNAtrongtrain nhưng evaluationđủSKU. Không chứng minh optimum/significance/costimprovement; khôngkhẳngđịnhimputationphục hồi cầu thật. WarningsAPIđãghi, hiệnpinnedversionschạyđược; nângversioncầnđổicategoricalunknown/eval_setAPI. Mọi kết quảthua baseline được giữnguyên, khôngpost-hoctuneđểépvượt.

## Kết quả Phase 5

- Chốt docs/EXPERIMENT_PROTOCOL.md trước chạy, giữ117tuần initial train và40tuần validation;38balanced origins cho H1–H3, tất cả models cùng origin/target. Initial cutoff03/07/2023, validation10/07/2023–08/04/2024. Không đọc Official Test để chọn tham số.
- Tạo baselines/backtesting/metrics, YAMLconfig, run_baselines.py và3filetests. Chạy8ứng viên thật: Naive, MA4/13/26, Seasonal Naive52, Croston0,1, SBA0,1, ETS(A,N,N)alpha0,1cố định (SES; không fit seasonal ETS/MLE, không thêm statsmodels).
- Lưu546.288OOF,68.286/model; metrics overall/horizon/store/product/pattern/origin. Pattern và MASE denominator fit trong từng origin. Không có series-origin all-zero trong38folds thật; synthetic zero-case đã test. Tất cả forecast không âm.
- SBA MAE tốt nhất2,0355/WAPE61,49%; Seasonal Naive RMSE tốt nhất6,7989; Croston cost thấp nhất34.119,8EUR với policy order-up-to3tuần cố định. Đây là mô tả validation, không phải final-test winner. Thứ hạng accuracy và cost khác nhau.
- Inventory dùng26tuần MA13warmup chung từzero state, cùng simulated state trước40tuần validation. Không phải lịch sử inventory thật hoặc official score; raw sales là demand mô phỏng. CSV có holding/shortage/fill/terminal pipeline; paths từngSKU/tuần có phasewarmup/validation.
-14testmới; toàn bộ121pass/0fail/0skip. Kết quả results/baselines/, XML reports/baselines_pytest.xml, diễn giải docs/BASELINE_REPORT.md. Hash protocol/config/input/code lưu trong manifest; dữ liệu nguồn bất biến.

### Giới hạn và bước tiếp theo Phase 5

Không tune alpha/windows/coverage bằng Official Test; không có kiểm định significance trên errors chồng lấn. Forecast target là observed sales có thể censored, chưa so4stockout methods. ETS chỉ fixed-level additive/no-trend/no-season; chưa fit lựa chọn cấu trúc. Historical cost dùng giả định common warm-up và không terminal salvage. Không khẳng định baseline tốt nhất theoMAE là policy tốt nhất. Phase6chỉ bắt đầu khi được yêu cầu.

## Kết quả Phase 4

- Tạo preprocessing, stockout_handler, features, targets, feature_pipeline và configs/features.yaml; giữ raw sales, nullable flags, missing và suspected censoring riêng. Không coi mọi zero là hết hàng hoặc nhu cầu thật bằng0.
- Bốn phương án raw/mask/weight/historical độc lập cho ablation. Historical chỉ dùng raw ở tuần có True trong13tuần trước, không dùng cùng tuần hay proxy làm donor. Không có donor thì giữ NA, không khẳng định phục hồi true demand.
- Feature theo từng origin: lags1/2/3/4/8/13/26/52, rolling4/13/26, trend, intermittency/zero/stockout/missing, hierarchy và target calendar. Scale mean trailing53tuần/min1 tại origin, có thể tắt. Training dùng cùng inference builder.
- Direct H1–H3: origin t là tuần sales mới nhất biết; target_week=t+h. Target training không vượt cutoff; observed/proxy/scaled target và weight chỉ xuất trong training, không có trong inference input. Cờ mới không có được che thành unknown bằng flags_available_through, không suy từ state mô phỏng.
- Chạy thực tế trên599cặp lịch sử, hai origin11/03 và18/03/2024, cutoff08/04/2024. Mỗi phương án xuất3.594training rows và1.797inference rows,48cột input. Đây là smoke pipeline, không phải thử accuracy/model.
- Raw/weight giữ effective không thiếu; mask tạo10.517NA; historical ước lượng3.730quan sát,6.787vẫnNA vì thiếu donor đủ điều kiện. Giữ nguyên raw và dữ liệu gốc. Chi tiết reports/features/summary.json, tám Parquet và log.
- Thêm15tests: expected tính tay, future perturbation cả4methods (preprocess/scaling/prediction inputs/training cutoff), thiếu cờ mới, train/inference equality, lag/scale/horizon/missing/no donor. Full suite107pass/0fail/0skip; XML và VALIDATION.md tại reports/features/. Hash source/input/artifacts đã kiểm chứng sau chạy.
- Tạo docs/PHASE4_PLAN.md, FEATURE_DICTIONARY.md, STOCKOUT_METHODOLOGY.md; cập nhật AGENTS/changelog. Không dùng nhãn EDA toàn kỳ làm feature, không đọc official test để chạy smoke. Pipeline reference implementation thiên về tính rõ ràng, chưa tối ưu runtime batch.

### Giới hạn Phase 4

Chưa chứng minh imputation/scaling/stockout features cải thiện accuracy hoặc inventory cost. Feature NA vẫn giữ nguyên; model cần lọc target NA và fit numeric imputer/encoder chỉ trên train nếu cần. Hierarchy coi tĩnh theo nguồn cung cấp. Không có reporting-delay theo từng row ngoài availability cutoff chung. Lỗi pandas bool không chứa NA ở lần test đầu đã sửa bằng normalize qua object rồi nullableboolean; không đổi nguồn. Phase5chỉ bắt đầu khi người dùng yêu cầu.

## Kết quả Phase 3

- Input historical_long.parquet khớp hash manifest Data Audit; 94.043 quan sát, 599 cặp thực tế, 157 tuần từ12/04/2021 đến08/04/2024. Không nạp test/benchmark làm dữ liệu EDA. Reference và historical processed đầu vào bất biến qua chạy.
- Tổng sales276.648đơn vị, mean2,9417/sample std10,4271/median1/P99=43/max494. Top Store61/Product124=15.518đơn vị; bottom Store61/Product230=50. Các bảng có toàn bộ67stores/297products và hierarchy đã được audit, kèm exposure/series counts.
- Zero40.614(43,1866%), False10.517(11,1832%), zero khi True30.097; missing0. Không impute hoặc tự suy ra lost demand; không dùng contemporaneous flags như feature dự báo.
- Demand segmentation mô tả: Smooth52, Erratic36, Intermittent318, Lumpy193. ADI=T/Npositive, CV²sample của sales dương, ngưỡng1,32/0,49; không bỏ các tuần0ở đầu/cuối. XYZ dùng CVsample toàn sales: X15/Y85/Z499 với ngưỡng0,5/1,0.
- ABC theo sản lượng: A203chuỗi/80,0523%, B255/15,0260%, C141/4,9218%; không có giá để gọi là ABC giá trị. Ties giữ cùng nhóm, crossing item giữ trong nhóm đang đi qua threshold.
- Trend tổng OLS slope4,7044đơn vị/tuần mỗi bước tuần; mean26tuần đầu1201,00/cuối2044,77, không gọi là tăng trưởng đã điều chỉnh mùa. ACF tổng lag1=0,5173/lag52=0,4628; medianseriesACF52≈0,0693. Không suy mùa vụ tổng thành pattern của mọi SKU.
- Upper Tukey IQR flags4.649ô(4,94%), có4seriesIQR=0; giữ nguyên toàn bộ. Max zero-run93tuần;371chuỗi có leadingzero. Không biết listing/promotion nên không tự cắt zero hoặc gán nguyên nhân outlier.
- Tạo src/segmentation.py và src/eda.py, scripts/run_eda.py. DemandSegmenter.fit bắt buộc training_end, refit mỗi fold; transform chỉ gắn nhãn đã fit/Unseen. Nhãn toàn kỳ có scope descriptive_only_not_model_features; không phải feature modeling.
- Xuất reports/eda/:32CSV trong tables/,16PNG+16SVG trong figures/, figure_catalog.csv, summary.json có provenance/code/artifact hashes. docs/EDA_REPORT.md tự sinh từ số liệu thật, có nhận xét/hàm ý mỗi nhóm và mỗi hình.
- Tạo và chạy notebooks/02_eda.ipynb(10code cells),03_stockout_analysis.ipynb(5code cells); build/verify scripts dùng venv và kernelspec tạm, không thêm dependency.
- Thêm22tests về segmentation/EDA; toàn bộ suite92pass/0fail/0skip, pytest XML reports/eda/pytest_results.xml. Có test tính tay công thức, boundaries/ties/zero/missing và perturb tương lai không đổi nhãn fit. Chi tiết reports/eda/VALIDATION.md.

### Giới hạn Phase 3 và bước tiếp theo

Chưa có thử nghiệm chứng minh phân nhóm cải thiện dự báo hoặc inventory cost. Tất cả thống kê toàn157tuần chỉ để báo cáo; phase modeling phải refit segmentation, scaling và các ngưỡng trong mỗi training fold. Cờ có thể sai, sales có thể bị censor; chưa biết ngày listing/giá/promotion. Chỉ khoảng3chu kỳ năm, năm biên không đủ tuần. Không có lỗi kiểm thử còn tồn tại; lỗi logger/Markdown khi phát triển đã sửa và chạy lại.

Phase4Stockout Handling & Leakage-safe Feature Engineering chỉ bắt đầu khi người dùng yêu cầu. Không áp nhãn toàn kỳ/IQR fence/seasonal index descriptive trực tiếp vào backtest, không dùng chi tiết benchmark test để chọn tham số.

## Kết quả Phase 2

- Đã phân tích từng hàm README/official simulator/benchmark/replay trong docs/INVENTORY_SIMULATION.md, xác minh timing đầu k→đầu k+2, context cuối k−1, lost sales không backorder, nhận hàng và bảo toàn tồn kho.
- Chạy original README entry point trong bản copy tạm byte-identical; không sửa benchmark MOVING_AVERAGE=13/COVERAGE=4. Setup Week1–2=913,8 EUR; score Week3–8=4.334,0 EUR; tổng8tuần=5.247,8 EUR. Khớp công bố, không có mismatch cần sửa dữ liệu/benchmark.
- Run nghiệm thu: reports/benchmark/20261127T181041_a938554a/. Lần trước 20261127T180745_14739843/ giữ nguyên; chạy lại sau cải thiện API pandas/manifest portability, không thay logic hoặc tham số policy. latest_reproduction.json trỏ đến run nghiệm thu bằng đường dẫn tương đối.
- Simulator riêng: src/inventory_state.py (absolute arrival pipeline), inventory_engine.py (config/step/run/replay), inventory_policy.py (as-of context/Protocol). Cost, lead time, review period, horizon và scoring window có cấu hình; các cấu hình khác default mang nhãn what-if.
- Adapter riêng opt-in, scoped import và subprocess trên bản copy; không ghi source/reference. Exporter reindex theo đúng khóa/template, từ chối missing/duplicate/âm/noninteger/nonfinite, mặc định không ghi đè; sáu CSV roundtrip qua official validator và scorer CLI thành công.
- Parity cùng sáu đơn original CLI, cùng initial/demand: 599×8×10=47.920 ô, 0 mismatch, max cell diff=0; weekly max diff≈1,14e−13 EUR, dưới abs tolerance1e−9/rtol0. So raw setup/score trước rounding; quantity so chính xác. Hai bộ đơn định trước zero/fixed7 cũng qua parity, không dùng so chi phí để tối ưu.
- Toàn bộ pytest Phase1+2: 70 pass/0fail/0skip, không warning ở lần cuối; XML reports/benchmark/pytest_results.xml. Ví dụ tính tay một SKU sáu tuần: total9,4/setup4,2/score5,2; kiểm tra thêm lead time0/1/2/3, review2, no backlog, pipeline, conservation, zero demand/inventory và policy copies/as-of.
- Bàn giao đầy đủ hai script reproduce/verify, bốn file tests mới, docs/PHASE2_PLAN.md, docs/INVENTORY_SIMULATION.md và reports/benchmark/BENCHMARK_REPORT.md; cập nhật acceptance/changelog/sources. Không thay requirements-lock.txt hoặc dependency.
- Hash reference khớp Phase1 và bất biến qua mỗi lần chạy; chi tiết Official Test chỉ giữ reports/benchmark/, không đi vào historical processed hoặc selection pipeline.

### Giới hạn và bước tiếp theo tại cuối Phase 2 (lưu trữ)

Không có lỗi test còn tồn tại. Cảnh báo pandas dayofweek ở lần đầu đã sửa trong code riêng sang day_of_week; không chỉnh official source. Cô lập là bản copy tạm/subprocess với cùng venv, không phải container bảo mật/dependency environment mới. Adapter scoped imports không thiết kế cho nhiều thread dùng đồng thời. Chưa xác thực archive upstream hay mô phỏng các ràng buộc ngoài VN2.

Chỉ bắt đầu Phase3EDA/demand segmentation khi người dùng yêu cầu. Không dùng chi tiết Official Test trong reports/benchmark/ để chọn feature, model, coverage hoặc safety factor. Đã quan sát kết quả benchmark cố định; không được mô tả các quyết định dựa trên test sau này như một final test độc lập.

## Kết quả Phase 1

- Đọc lại quy tắc, toàn bộ README/ba script và text 13 trang PDF tham khảo. Nguồn nguyên bản không thay đổi; hash khớp Phase 0 và trước/sau audit.
- Tạo src/config.py, src/data_loader.py, src/data_audit.py, scripts/run_data_audit.py; cấu hình đường dẫn portable qua DataConfig, CLI và VN2_DATA_DIR. Có pyproject.toml cấu hình pytest.
- Tạo và chạy notebooks/01_data_audit.ipynb (5 code cells); script verify_phase1_notebook.py dùng Python venv và kernelspec tạm, không cài kernel cố định.
- Kiểm tra đủ 13 CSV: 599 khóa duy nhất/file, 67 cửa hàng, 297 sản phẩm; cùng thứ tự template, không missing/duplicate/âm/nonfinite/số đơn vị không nguyên/cờ sai. Lịch thứ Hai liên tục, snapshot chồng lấn không khác biệt, hierarchy không xung đột ở 10 quan hệ.
- Historical 157 tuần (12/04/2021–08/04/2024), 94.043 quan sát. 40.614 sales=0 (43,1866%); 10.517 In Stock=False (11,1832%); 30.097 sales=0 nhưng In Stock=True. Không có missing sales/flags. Không suy luận cầu mất từ những cờ này.
- Wide→long giữ đủ 599 cặp, không sinh tích Descartes. Join Store/Product/date và Master bằng Store/Product có kiểm tra cardinality/coverage. Xuất data/processed/historical_long.csv và .parquet (94.043×15); không sửa giá trị, impute hay loại outlier.
- Tách historical/test trong API. Mặc định chặn test; lịch sử không đọc Sales Week 1–8, không trả cờ tương lai hoặc Initial State tại cutoff trước Week 0. Audit test chỉ schema/domain/missing/khóa/lịch và equality, không thống kê nhu cầu test.
- Báo cáo reports/data_audit/ gồm inventory/schema/checksum, key/snapshot/hierarchy consistency, quality theo series và bảng chéo zero–stockout, summary có provenance, pytest_results.xml.
- 11/11 audit checks đạt. Pytest thực tế: 31 pass, 0 fail, 0 skip; notebook 5/5 code cells chạy thành công. Không có kết quả benchmark hoặc ML.
- Chi tiết: docs/PHASE1_PLAN.md, docs/DATA_DICTIONARY.md, docs/DATA_QUALITY_REPORT.md. requirements-lock.txt và dependency venv giữ nguyên; pypdf chỉ cài riêng ở thư mục tạm để đọc PDF.

### Những điểm cần xác minh tiếp

- Winner report ghi stockout khoảng 10,6%; trên 157 tuần lịch sử cục bộ là 11,1832%. Chưa biết phạm vi/mẫu số của số công bố; không dùng test để tìm cách khớp.
- Winner report mô tả chỉ có sales mới ở các vòng, trong khi runner hiện có cấp cờ quá khứ tương ứng. Theo runner chính thức khi tái lập; nếu thử không có cờ mới phải ghi riêng kịch bản.
- Initial State có các trường giao dịch bằng 0 và End Inventory dương: giữ nguyên vì đây là khởi tạo, không phải tuần lịch sử đã vận hành. Không dùng snapshot này làm lịch sử tồn kho doanh nghiệp.
- Chưa có mẫu trường, xác thực archive/commit upstream, kiểm chứng cờ với nhà bán lẻ; Master không có ngày hiệu lực. Git vẫn chưa có commit.
- Lỗi phát triển đã sửa: st_size là thuộc tính; tổng số mô tả cột đúng 1.657. Không còn lỗi kiểm thử. Cảnh báo thư viện notebook trên Windows không làm lỗi cell.

### Bước tiếp theo tại cuối Phase 1 (lưu trữ)

Chỉ khi người dùng yêu cầu: Phase 2 tái lập benchmark cố định trong quy trình cô lập và simulator parity từng SKU/tuần. Chưa được phép tinh chỉnh policy từ Official Test.

## Lưu trữ hiện trạng Phase 0

- Workspace ban đầu: .git/, .venv/, reference/, AGENTS.md rỗng, requirements-lock.txt. Không có source nghiệp vụ, dashboard, tests hay kết quả thực nghiệm.
- Git 2.56.1.windows.1; nhánh master chưa có commit; tệp ban đầu đều untracked. Không commit/push trong Phase 0.
- Python mặc định 3.15.1; .venv Python3.11.9. Dùng đường dẫn tường minh tới venv.
- pip check thành công; import numpy/pandas/LightGBM/CatBoost/sklearn/Streamlit/pytest/plotly thành công; lock không có sai khác.
- 18 tệp reference: 13 CSV, README, 3 Python, PDF. university/ rỗng. Cả 13 CSV có599 hàng và599 khóa duy nhất,67 stores,297 products, cùng thứ tự khóa. Week0 sales159 cột; In Stock167; Master8; Initial State12; template3 (`Store,Product,0`).
- Schema chi tiết, kích thước, encoding UTF-8 tương thích, checksum và phiên bản môi trường: reports/phase0_audit.json.

## Mức sẵn sàng tại cuối Phase 0 (lưu trữ)

Đủ đầu vào và môi trường để bắt đầu Phase 1. Chưa đủ bằng chứng để tuyên bố dữ liệu sạch, simulator tương đương hay mô hình hiệu quả. Nguồn cục bộ khớp mô tả quy tắc nhưng chưa có hash upstream/commit để xác thực nguồn gốc. Cờ In Stock có tuần tương lai, phải cắt theo cutoff. Chưa có mẫu luận văn trường và chưa đọc toàn văn PDF.

## Bàn giao và xác minh Phase 0 (lưu trữ)

Đã tạo quy tắc AGENTS, kế hoạch, research design, acceptance criteria, sources, báo cáo Phase0, script audit, gitignore và changelog. Kiểm tra cấu trúc cuối:7 đạt/0 không đạt; đây là audit checks, không phải unit tests. Unit tests:0 chạy,0 fail,0 skip vì chưa có source nghiệp vụ. Lần đầu check đếm reference kỳ vọng17 thay vì18 bị fail; đã sửa kỳ vọng theo kiểm kê13CSV+3scripts+README+PDF và chạy lại.

Chi tiết12 mục báo cáo: docs/PHASE0_REPORT.md. Bước tiếp theo chỉ khi được yêu cầu: Phase1 loader và data quality, giữ nguyên dữ liệu gốc.
