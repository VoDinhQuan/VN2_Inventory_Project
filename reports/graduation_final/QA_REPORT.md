# Graduation Final — Báo cáo kiểm thử và tính nhất quán

Ngày 03/12/2026. **Đạt các kiểm tra kỹ thuật trong phạm vi máy/tài sản hiện tại.** Chưa chứng nhận bản nộp theo trường, năng lực bảo vệ cá nhân, production hoặc unseen scientific test. Không đóng các findings nghiên cứu gốc chỉ vì lượt QA này đạt.

## 1. Kết quả cuối được sử dụng

| Nhóm | Kết quả thực tế | Bằng chứng |
|---|---|---|
| Full pytest: unit/integration/regression + audit tooling | **322 passed**, 0 failure/error/skip; 3 warnings V1 | `evidence/20261203_final/full_tests_acceptance.xml`, log, `test_execution_acceptance.json` |
| Test riêng công cụ mới sau sửa/typing | 6 passed | `helper_tests_post_typing.xml` |
| Type check hai công cụ mới | 0 lỗi; exit 0 | `mypy_final.log`, `mypy_execution_final.json` |
| Dependency compatibility | No broken requirements found; exit 0 | `pip_check.log`, execution JSON |
| Audit hệ thống chỉ đọc | 10/10 nhóm kiểm đạt | `audit_final/verification.json` |
| HTTP thật | 21 thao tác đạt; CSV HTTP 200 | `http/summary.json`, response snapshots |
| Chrome thật | Sáu trang × hai viewport, đủ filter/render, không JS exception/tràn ngang toàn trang | `browser/checks.json`, 12 screenshots |
| Chọn dòng | Click canvas dòng thứ hai, đúng cửa hàng 0 / sản phẩm 182 | `browser/order_selected.png`, `row_selection` |
| Bản thảo gọn | 55 vị trí binding, 7 bảng và 3 hình từ nguồn thật; tái tạo chính xác đạt | `render_02/bindings.json`, report và template |

Pytest cuối mất **203,16 giây**, subprocess **205,24 giây**. Lượt 321 tests trước khi bổ sung regression selector cũng được giữ; không dùng nó làm lượt nghiệm thu cuối. Sau type annotations/guard pointer của công cụ mới, sáu helper tests và renderer được chạy lại; source nghiên cứu và UI không thay đổi.

Ba warnings thuộc Pandas categorical và LightGBM `eval_set` trong tests V1. Bare Python kiểm cache có thể ghi “No runtime found”; không phải exception trong website. Không nâng dependency hoặc đổi trọng số để giấu warnings. `pip check` không là CVE audit/pentest.

## 2. Source, provenance, model và temporal validation

AST inventory rà soát 155 file Python và kiểm import các module thư viện an toàn. App/page scripts được thực thi bằng AppTest/HTTP/Chrome, không import như thư viện vì có UI body. Inventory tĩnh không chứng minh dynamic code không dùng và không được dùng để xóa module.

`research_audit` kiểm **546.288 baseline OOF rows** và **751.146 forecasting/quantile OOF rows**, đủ cặp tại mọi origin/horizon, nhãn khớp historical, target alignment/cutoff hợp lệ và dự báo hữu hạn không âm. Tái tính **192 metric cells**, sai khác lớn nhất **0**; cả hai study có hai trials hoàn tất. Kiểm **165 bundles** về params, feature schema không chứa nhãn và số training rows hợp lệ theo cutoff. Model load chỉ dùng tài sản local được bảo toàn checksum.

Sáu final bundles của EXP06S/EXP05S được dùng để tái suy luận **3.594** forecast tại origin 08/04/2024. Sai khác lớn nhất với prediction đã lưu là **0**. Đây là tái tạo inference tại origin đã có, không train hoặc tạo scientific evaluation mới.

Frozen manifest, journal commit-before-reveal và các hash đơn được kiểm. Parity tái chấm chính **16 bộ đơn cũ**, không tạo đơn từ actual test; cell quantities/state/cost khớp với tolerance như hồ sơ parity. Vì test đã được quan sát trước, kiểm này không biến nó thành unseen test.

## 3. Database, metric scopes và Order-up-to

SQLite integrity `ok`, foreign-key violations **0**, **372** source artifact checksums được đối chiếu. Raw master/initial state, pipeline, cumulative values, quantities và chi phí khớp nguồn. Dữ liệu được giữ theo split/scope; What-if là scenario riêng.

Năm đại diện được kiểm lại từ Forecasts + WeeklySales: mỗi cấu hình có **10.782** forecast pooled, còn **8.985** khi cắt target vào score window. MAE/RMSE/WAPE/Bias được tính trực tiếp; không ép metric của hai scope bằng nhau. Average Inventory là mean tồn cuối/cặp–tuần, khác tổng tồn snapshot trên website.

Tái tính **14.376** đơn của bốn cấu hình Order-up-to bằng tổng H1–H3, on-hand và toàn pipeline; lượng đặt khớp đơn lưu. Nguồn Week 0 là RawInitialStates, không được mặc định hàng đang về bằng 0 khi bảng generated chưa có Week 0. Official Benchmark giữ policy riêng.

CSV tải qua HTTP đủ **599 cặp**, đúng schema/thứ tự template và quantities so PurchaseOrders. HTTP kiểm CSV không bị thu hẹp khi bật chỉ Orders > 0 hoặc tìm kiếm rỗng. Toàn bộ 16 cấu hình và SKU khó giữ nguyên.

## 4. Bảo toàn website và bằng chứng

Baseline có **2.045 file**; năm file tài liệu được phép cập nhật là README, status, changelog, ML scope và checklist. **2.040 file baseline khác** được bảo toàn, trong đó **55 file website/cấu hình/launcher** giữ nguyên SHA-256. Không đổi source ML/feature/policy/simulator, models, database, raw data, results hoặc báo cáo đã khóa.

12 bảng và 135 bindings của bản nghiên cứu gốc được kiểm lại mà không chạy helper legacy ghi đè VALIDATION cũ. Phần checklist mới được thêm trước nội dung lịch sử; các chuỗi đã binding cũ vẫn còn. Nhánh GitHub có sẵn chỉ thêm scope; đã giữ commit người dùng và snapshot nội dung trước sửa.

Ứng dụng được khởi chạy bằng CLI tương đương launcher trong localhost riêng. Không thực hiện double-click bằng chuột trên desktop người dùng; khả năng launcher được hỗ trợ bằng nội dung batch nguyên byte và entry runtime thật. Chrome dùng profile tạm, các process do công cụ mở đã được dừng; không dừng app/Chrome của người dùng.

## 5. Ảnh thật của sáu trang

Đã mở xem ảnh sáu trang ở 1440; DOM/runtime kiểm cả 1280 và 1440. Không tuyên bố đã đọc từng pixel ở mọi viewport. Website không được thiết kế lại trong lượt này.

| Trang | 1280 × 800 | 1440 × 900 |
|---|---|---|
| Tổng quan | [Ảnh](evidence/20261203_final/browser/overview_1280.png) | [Ảnh](evidence/20261203_final/browser/overview_1440.png) |
| Phân tích dữ liệu | [Ảnh](evidence/20261203_final/browser/analysis_1280.png) | [Ảnh](evidence/20261203_final/browser/analysis_1440.png) |
| Dự báo | [Ảnh](evidence/20261203_final/browser/forecast_1280.png) | [Ảnh](evidence/20261203_final/browser/forecast_1440.png) |
| So sánh | [Ảnh](evidence/20261203_final/browser/compare_1280.png) | [Ảnh](evidence/20261203_final/browser/compare_1440.png) |
| Tồn kho | [Ảnh](evidence/20261203_final/browser/inventory_1280.png) | [Ảnh](evidence/20261203_final/browser/inventory_1440.png) |
| Đặt hàng | [Ảnh](evidence/20261203_final/browser/orders_1280.png) | [Ảnh](evidence/20261203_final/browser/orders_1440.png) |

Ảnh không là bằng chứng thay thế số liệu. KPI được đối chiếu bằng SQL và artifacts. Đồ thị thesis mới được tạo bằng Matplotlib từ bảng thật; đã kiểm hình, không dùng ảnh minh họa AI. Mermaid là nguồn sơ đồ chỉnh sửa được, chưa phải bản dàn trang DOCX/PDF.

## 6. Lỗi công cụ/tài liệu đã phát hiện và sửa

- `audit_01` có một check lỗi vì công cụ mới ghép Week 0 như generated state, làm thiếu hàng khi join. Đã sửa lấy initial on-hand/pipeline từ RawInitialStates; regression snapshot có pipeline được thêm. `audit_02` và `audit_final` đạt đủ 10 nhóm; không sửa dữ liệu hoặc engine.
- Một lượt helper tests có NameError do đặt nhầm tail assertion; XML lỗi được giữ. Đã sửa tests mới và chạy lại, không đổi hoặc xóa tests cũ.
- `render_01` chọn nhầm hàng đầu file inventory cho số tuần, tạo giá trị 0. Bản lỗi giữ ở `render_01/GRADUATION_REPORT_DRAFT.initial.md`, **không dùng làm bản thảo hiện hành**. Selector Sales được sửa và thêm guard so giá trị với ledger gốc; regression kiểm không dùng hàng đầu. Bản hiện hành `render_02` ghi 157 tuần và verify tái tạo chính xác đạt.
- Mypy ban đầu cần namespace flag và ba annotations/guard pointer ở công cụ mới. Đã dùng `--explicit-package-bases`, bổ sung annotation và lỗi rõ khi thiếu completed-run pointer. Type check cuối đạt; không thêm package init hoặc sửa imports frozen.
- Chênh lệch fill LightGBM trong scope được sửa rounding từ 11,4778 (trừ hai phần trăm đã làm tròn) sang **11,4777 điểm phần trăm** từ số chưa làm tròn. Không đổi metric nguồn; bản scope remote ban đầu được giữ riêng.

## 7. Giới hạn và việc còn thiếu

Tuning ít, test ngắn, prior test exposure/aborted technical run, observed sales khác latent demand và thiếu unseen external test vẫn giữ. Chưa xử lý các knobs legacy, ADI V1 khi missing hoặc constant global target của CatBoost bằng một model mới. Những vấn đề này không tự được đóng bởi lượt QA hiện tại.

Cold deep-link `/compare` của baseline có thể hiện dialog native; luồng kiểm chứng mở URL gốc rồi dùng sidebar. Không sửa UI/framework để vượt yêu cầu giữ nguyên website. Chưa kiểm mới toàn bộ tablet/mobile, mọi browser/SKU/filter combination, clean install hoặc security/accessibility toàn diện. Các bằng chứng viewport cũ được giữ nhưng không gọi là lượt chạy mới.

Chưa có mẫu trường, hồ sơ hành chính, PDF/DOCX cuối, duyệt giảng viên, kiểm tra đạo văn, rehearsal hoặc bộ slide nộp. Bản thảo hiện tại đủ nội dung rút gọn và nguồn số; các bước còn thiếu nằm trong checklist, không tự đánh dấu hoàn tất.

## 8. Lệnh tái kiểm chứng

Chọn output mới; không ghi đè artifacts nghiên cứu hoặc thư mục bằng chứng đã có:

```powershell
.venv/Scripts/python.exe -X utf8 -m pytest -q tests audit_tools/phase13_1/tests --junitxml=DUONG_DAN_MOI/tests.xml
.venv/Scripts/python.exe -X utf8 scripts/verify_graduation_final.py --baseline reports/graduation_final/evidence/20261203_final/baseline_files.json --output DUONG_DAN_MOI/audit
.venv/Scripts/python.exe -X utf8 scripts/smoke_retail_analytics.py --output DUONG_DAN_MOI/http
.venv/Scripts/python.exe -X utf8 scripts/check_retail_analytics.py --phase after --output DUONG_DAN_MOI/browser --widths 1280 1440 --sidebar
```

Bản thảo được tạo từ template mới, không builder Phase12. `build_graduation_report.py --verify-only` kiểm lại exact regeneration và source hashes; để biên tập một phiên bản khác, chọn output và destination mới, giữ bản đã binding. Lượt hoàn thiện không thực hiện research retraining hay quyết định Official Test mới.
