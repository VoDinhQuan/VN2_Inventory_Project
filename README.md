# Retail Inventory Intelligence — VN2

## Graduation Release — chốt 05/12/2026

Dừng phát triển tính năng trên `ui/antigravity-final-redesign`, giữ ứng dụng baseline `b3712b1c` và entry `dashboard/graduation_app.py`. Không đổi UI/ML/dataset/database/frozen results hoặc policy. [Hồ sơ release](reports/final_release/20261204_b3712b1c/RELEASE_REPORT.md) · [QA mới](reports/final_release/20261204_b3712b1c/QA_REPORT.md) · [Manual hiện hành](docs/release/USER_MANUAL.md) · [Demo/checklist](docs/release/DEMO_AND_ACCEPTANCE.md).

Chạy `run_dashboard.bat`, hoặc `.venv/Scripts/python.exe -m streamlit run dashboard/graduation_app.py --server.address=127.0.0.1`. Trên máy nhận cần bộ assets hợp lệ và Python3.11.9/requirements-runtime cùng constraints; bare clone chưa đủ. [Inventory, SHA và hướng dẫn offline](docs/release/OFFLINE_HANDOVER.md) xác định file/bytes và giới hạn quyền phân phối/cài sạch; chưa phát hành gói raw/PDF public.

Release chạy mới **44 UI tests +7 CLI tests**, sáu trang live/45 thao tác/12 CSV, SQLite integrity/FK và372 registry hashes đạt. **336 snapshot tests** là bằng chứng baseline đã kiểm lại XML/collection/source; **root vẫn333 pass/2 fail/1 error** do reference20-vs18. Giữ hai UI files và frozen guard; xem [test profiles và lệnh đúng](docs/release/TEST_PROFILES.md). Không dùng PASS của snapshot để nói root đã PASS.

[Bản báo cáo cập nhật riêng](reports/thesis_release/20261204/README.md) có bảy chương, sáu ảnh, sơ đồ và [kết quả16 cấu hình có nguồn](reports/thesis_release/20261204/EXPERIMENT_SUMMARY.md). Bản thảo gốc và findings khoa học giữ nguyên. Các mục bên dưới là lịch sử các phiên bản/pipeline nghiên cứu; không cần train/import/replay để demo.

## Phiên bản hiện hành — tiếp quản Antigravity, 04/12/2026

Nhánh `ui/antigravity-final-redesign` tiếp tục từ WIP `0a0e51ff`, giữ thiết kế Antigravity và entry `dashboard/graduation_app.py`. Hoàn thiện sáu trang, nhãn phạm vi/ngày lọc, reset, biểu đồ, bảng và giải thích đơn; không đổi ML/dữ liệu/database/results.

Mở `run_dashboard.bat` hoặc chạy `.venv/Scripts/python.exe -m streamlit run dashboard/graduation_app.py --server.address=127.0.0.1`. [HANDOVER.md](HANDOVER.md) ghi trạng thái và cách tiếp tục; [hướng dẫn sau tiếp quản](docs/ANTIGRAVITY_TAKEOVER_GUIDE.md), [audit](reports/antigravity_redesign/takeover_20261204/TAKEOVER_AUDIT.md) và [QA/ảnh nghiệm thu](reports/antigravity_redesign/takeover_20261204/QA_REPORT.md) ghi bằng chứng thực thi.

Playwright kiểm 18 tổ hợp trang/desktop, 45 biểu đồ và 45 thao tác; 12 CSV tải thật được kiểm riêng, HTTP21 đạt. Full336 tests đạt trong **snapshot có reference V1**, giữ nguyên source/manifest và có copy guard exit0. **Pytest trực tiếp ở root vẫn bị guard V1 chặn** vì hai design files trong `reference/ui/` làm inventory thành 20 thay vì 18. Dùng `scripts/run_ui_acceptance.py` theo hướng dẫn; không nới guard hoặc sửa dữ liệu để làm xanh kết quả. Đây là giới hạn profile tái lập, được công khai cùng log thất bại.

## Bản trước — Retail Analytics Redesign, 04/12/2026

Sáu trang tiếng Việt trên nhánh `ui/retail-redesign-20261204`: Tổng quan, Phân tích dữ liệu, Dự báo, So sánh, Tồn kho và Đặt hàng. Tổ chức lại layout chung, KPI/biểu đồ/bảng, actual–forecast tổng quan theo một horizon và giải thích quyết định chọn dòng. Dữ liệu, models và kết quả nghiên cứu được bảo toàn.

Mở `run_dashboard.bat` hoặc chạy từ thư mục dự án:

```powershell
.venv/Scripts/python.exe -m streamlit run dashboard/graduation_app.py --server.address=127.0.0.1
```

[Hướng dẫn sáu trang và demo](docs/RETAIL_REDESIGN_GUIDE.md) · [Design system](docs/RETAIL_REDESIGN_DESIGN_SYSTEM.md) · [Kế hoạch/bằng chứng run mới](reports/retail_redesign/20261204/PLAN.md). Dùng URL gốc và sidebar. Đây là hệ thống dùng tồn kho mô phỏng lịch sử, không phải kho trực tuyến. `dashboard/app.py` vẫn là entry Enterprise 12 trang lưu cho đối chiếu; launcher mở đúng bản sáu trang.

[Báo cáo triển khai](reports/retail_redesign/20261204/IMPLEMENTATION_REPORT.md) · [QA và giới hạn kiểm chứng](reports/retail_redesign/20261204/QA_REPORT.md). Full suite 331 test đạt; Chrome kiểm sáu trang tại 1280/1440/1920 px, HTTP/CSV và checksum tài sản được kiểm riêng trong run này.

## Graduation Final — lộ trình đồ án gọn

Nhánh `graduation/ml-simplified-final` giữ nguyên website Retail Analytics 1.1 và toàn bộ nghiên cứu đã khóa. Trọng tâm trình bày: LightGBM, CatBoost; Official Benchmark, MA26, Croston; Order-up-to. Năm đại diện là EXP01/02/03/06S/05S, còn đủ 16 cấu hình trong phần nâng cao. Không phải một lần huấn luyện hay chọn lại mô hình trên test.

Đọc theo thứ tự: [phạm vi ML](docs/ML_GRADUATION_SCOPE.md) → [giải thích cho sinh viên](docs/ML_EXPLANATION_FOR_STUDENT.md) → [kiến trúc dễ đọc](docs/SIMPLIFIED_ARCHITECTURE.md) → [bản thảo gọn](reports/thesis/GRADUATION_REPORT_DRAFT.md) → [chuẩn bị bảo vệ](docs/GRADUATION_DEFENSE_GUIDE.md). [Checklist](docs/FINAL_CHECKLIST.md) giữ rõ việc đã kiểm và việc sinh viên/GVHD còn phải làm.

Mở bằng chuột `run_dashboard.bat`. Công cụ kiểm chứng mới chỉ đọc artifacts và ghi vào output mới:

```powershell
.venv/Scripts/python.exe -X utf8 scripts/verify_graduation_final.py --baseline reports/graduation_final/evidence/20261203_final/baseline_files.json --output reports/graduation_final/evidence/MOT_RUN_MOI
```

[Bàn giao và phạm vi thay đổi](reports/graduation_final/IMPLEMENTATION_REPORT.md) · [QA thực thi mới](reports/graduation_final/QA_REPORT.md). Cần bộ assets/database hợp lệ trên máy; không tạo dữ liệu thay thế nếu bare clone thiếu tài sản. Các lệnh train/replay legacy bên dưới mô tả nghiên cứu gốc và có thể ghi đầu ra canonical; chúng không cần cho luồng demo.

## VN2 Intelligence — Retail Analytics, phiên bản 1.1

Giao diện sáu trang trên nhánh `ui/retail-analytics-upgrade`, kế thừa bản `376bc6d3` và tái sử dụng backend/kết quả V1. Có đối chiếu Benchmark theo cấu hình đang xem, phân tích sản phẩm, chi phí tồn kho và lọc cặp cần đặt hàng. Trên Windows mở `run_dashboard.bat` hoặc chạy từ thư mục dự án:

```powershell
.venv/Scripts/python.exe -m streamlit run dashboard/graduation_app.py --server.address=127.0.0.1
```

[Hướng dẫn hiện hành và demo](docs/RETAIL_ANALYTICS_GUIDE.md). Entry Enterprise 12 trang `dashboard/app.py` cùng toàn bộ chức năng/tests/tài liệu cũ được giữ để đối chiếu. Không cần huấn luyện lại mô hình. Cần bộ database và artifacts đã bàn giao; không tạo dữ liệu thay thế khi thiếu assets.

[Kế hoạch và tiêu chí nghiệm thu](docs/RETAIL_ANALYTICS_UPGRADE_PLAN.md) · [Báo cáo nâng cấp và QA](reports/retail_analytics/20261203_upgrade/IMPLEMENTATION_REPORT.md). Ảnh thật trước/sau và logs được lưu riêng trong cùng thư mục, không ghi đè bằng chứng phiên bản trước.

Hồ sơ bản trước: [Hướng dẫn Professional](docs/USER_MANUAL_GRADUATION.md) · [Design System](docs/UI_DESIGN_SYSTEM.md) · [Triển khai](reports/graduation_ui/IMPLEMENTATION_REPORT.md) · [QA](reports/graduation_ui/QA_REPORT.md).

Hệ thống hỗ trợ quyết định tồn kho bán lẻ bằng tiếng Việt: audit dữ liệu, dự báo H1–H3, mô phỏng lost sales, so sánh chính sách và dashboard Streamlit. Đây là hệ thống nghiên cứu chạy local; tồn kho và đơn hàng hiển thị là kết quả mô phỏng, không phải trạng thái doanh nghiệp thời gian thực.

Pipeline và phần mềm đã thực hiện qua Phase 0–11; bản thảo và chuẩn bị bảo vệ thuộc Phase12 bên dưới. Xem [PROJECT_STATUS.md](PROJECT_STATUS.md), [báo cáo QA](reports/qa/TEST_REPORT.md) và [giới hạn](docs/KNOWN_LIMITATIONS.md). Kết quả chạy thật và số công bố được phân biệt trong báo cáo thực nghiệm; không cam kết mô hình ML luôn thắng baseline.

Phase12 đã bổ sung [bản thảo bảy chương và tài liệu bảo vệ](reports/thesis/README.md), [bản gộp](reports/thesis/THESIS_FULL.md), [kiểm chứng số liệu](reports/thesis/VALIDATION.md) và [checklist trước nộp](docs/FINAL_CHECKLIST.md). Chưa có mẫu trường/GVHD duyệt hoặc bản dàn trang nộp; APA7 tạm thời. Đây là bước tài liệu, không phải thí nghiệm/test mới thay thế kết quả QA Phase11.

## Cài đặt từ môi trường sạch

Môi trường đã kiểm chứng: Windows, Python **3.11.9**, SQLite đi kèm Python. Cần Git, kết nối package index và đủ dung lượng cho môi trường, dữ liệu, database (~670 MiB) và sandbox tái lập. Linux/macOS chưa được chứng nhận bằng lần chạy này.

```powershell
Set-Location C:\duong-dan\VN2_Inventory_Project
py -3.11 --version
py -3.11 -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements-qa.txt
.venv/Scripts/python.exe -m pip check
```

Kiểm tra đúng Python 3.11.9 trước khi tạo môi trường. `requirements-runtime.txt` dành cho chạy ứng dụng; `requirements-qa.txt` thêm pytest/mypy/notebook validator và smoke client. Các dependency gián tiếp được ràng buộc bởi `requirements-phase10-lock.txt`; đây là khóa phiên bản quan sát được, chưa có wheel hashes hay đảm bảo package index còn cung cấp wheel mãi mãi. Các lock phase trước được giữ để truy xuất lịch sử.

**Git clone đơn thuần chưa đủ.** Dữ liệu `reference/`, model binaries, database và một phần artifacts không được lưu toàn bộ trong Git. Phải nhận bộ tài sản VN2 hợp lệ đã bàn giao, giữ nguyên đường dẫn tương đối, so SHA-256 với manifest. Không thay file thiếu bằng dữ liệu giả hoặc model mới tùy ý.

Các thành phần cần có để xem đầy đủ dashboard/QA:

- `reference/`: tài liệu/source chính thức và các CSV gốc; xem `docs/DATA_DICTIONARY.md` và `reports/data_audit/`.
- `data/processed/historical_long.parquet`: dữ liệu lịch sử chuẩn hóa, có thể tạo lại bằng Data Audit.
- `models/phase6/*.joblib`, `results/baselines/`, `results/forecasting/`, `results/policy_validation/`: artifacts lịch sử và model được chọn.
- `results/official_test/20261127T195727_7863611b/`, `latest.json` và `reports/final_experiments/` tương ứng: manifest, journal, đơn, dự báo, kết quả và checksums.
- `database/vn2.sqlite3`, `reports/database/`: projection SQLite và provenance. Có thể tạo DB mới từ các nguồn đầy đủ đã xác minh.

Chỉ load `.joblib` từ bộ tài sản tin cậy và đúng hash: định dạng pickle có khả năng thực thi mã. Không tải file model bất kỳ lên ứng dụng.

## Chạy ứng dụng Enterprise 12 trang (giữ để rollback)

```powershell
.venv/Scripts/python.exe -m streamlit run dashboard/app.py --server.address=127.0.0.1
```

Mở địa chỉ localhost do Streamlit in ra. [Hướng dẫn 12 trang](docs/USER_MANUAL.md) giải thích bộ lọc, đơn vị KPI, xuất VN2 CSV và phạm vi What-if. Không fit lại model khi đổi bộ lọc. Agent API chỉ được bật bằng CLI khi kiểm thử; không cần bật để sử dụng. Cấu hình đường dẫn qua `VN2_DATA_DIR` và `VN2_DB_PATH` theo [hướng dẫn tái lập](docs/REPRODUCIBILITY_GUIDE.md).

## Kiểm thử và audit không phá hủy

```powershell
.venv/Scripts/python.exe -X utf8 scripts/run_all_checks.py
```

Runner tạo thư mục mới `reports/qa/runs/<UTC_timestamp>_<id>/`, kiểm tra dependency, manifest/journal, OOF/metrics/cutoff, parity cùng đơn đã lưu, DB, secrets pattern, mypy, toàn bộ pytest và server Streamlit thật. `summary.json` ghi exit/status từng bước; `reports/qa/latest_checks.json` trỏ lần mới nhất. Thiếu tài sản hoặc dùng `--skip-tests`/`--skip-dashboard` không được coi là nghiệm thu đầy đủ. Không chạy Python `-O`.

```powershell
.venv/Scripts/python.exe -m pytest -q
```

Tests gồm unit, integration, regression và AppTest. QA Phase11 đã thực chạy cả môi trường dự án và môi trường mới; số lượng/bằng chứng cuối cùng nằm trong TEST_REPORT, không nhúng metric thực nghiệm vào UI.

## Tái lập data → train → evaluate

Cách khuyến nghị là sandbox riêng, giữ nguyên artifacts đã đóng băng:

```powershell
.venv/Scripts/python.exe -m venv reports/qa/clean_env
reports/qa/clean_env/Scripts/python.exe -m pip install -r requirements-qa.txt
.venv/Scripts/python.exe -X utf8 scripts/reproduce_isolated.py --python reports/qa/clean_env/Scripts/python.exe --stages data baselines train evaluate
```

Script lấy snapshot Git local, kiểm tra và chép source frozen/reference theo hash, chạy các entry point trong `reports/qa/work/reproduce_<id>/`. Không tạo đơn Official Test mới. Đọc log và `reports/qa/isolated_reproduction.json`; cần đủ tất cả stage mới gọi là full historical retraining. Không lặp lệnh tạo venv lên môi trường đang dùng.

Trong **bản copy nghiên cứu mới**, các entry point riêng là:

```powershell
.venv/Scripts/python.exe scripts/run_data_audit.py
.venv/Scripts/python.exe scripts/run_eda.py
.venv/Scripts/python.exe scripts/build_feature_samples.py
.venv/Scripts/python.exe scripts/run_baselines.py
.venv/Scripts/python.exe scripts/train_models.py
.venv/Scripts/python.exe scripts/evaluate_forecasts.py
.venv/Scripts/python.exe scripts/optimize_policies.py
```

Các entry point cũ ghi output cố định: không chạy vào workspace nghiệm thu để tránh ghi đè bằng chứng. Runner huấn luyện v1 có các knob bị hardcode; guard Phase11 chỉ cho phép cấu hình canonical, xem CODE_REVIEW. Thay seed/window/trees cần implementation và protocol phiên bản mới, không chỉ sửa YAML.

Không chạy lại `run_experiments.py` hoặc `run_official_test.py` như bước kiểm tra cài đặt. Chúng thuộc protocol final test đã đóng băng; mọi lần đánh giá mới phải có run/version/lý do và công khai test đã được quan sát. QA hiện tại chỉ replay những đơn cũ để kiểm tra parity.

## Tạo database mới khi đã có đủ artifacts

```powershell
.venv/Scripts/python.exe scripts/init_database.py --db database/rebuilt.sqlite3
.venv/Scripts/python.exe scripts/import_results.py --db database/rebuilt.sqlite3 --include-validation --report reports/qa/rebuilt_import.json
$env:VN2_DB_PATH = 'database/rebuilt.sqlite3'
.venv/Scripts/python.exe -m streamlit run dashboard/app.py --server.address=127.0.0.1
```

CLI import sử dụng validation boundary Phase11, kiểm tra journal đầy đủ và đối soát values khi reuse. Core importer v1 giữ nguyên vì provenance; không gọi trực tiếp helper legacy để bỏ qua chốt kiểm tra. DB là projection hậu nghiệm, training vẫn đọc artifacts file. Không có incremental migration tự động cho snapshot mới.

## Cấu trúc và tài liệu

`src/`: data/features/forecast/policy/simulator/metrics/repositories tách lớp; `scripts/`: orchestration; `configs/`: protocol/config; `database/`: schema/projection; `dashboard/`: UI/services/components; `tests/`: kiểm thử; `results/`: artifacts; `reports/`: bằng chứng; `docs/`: phương pháp và thiết kế.

[SRS](docs/SRS.md) · [Kiến trúc](docs/SYSTEM_ARCHITECTURE.md) · [Data Dictionary](docs/DATA_DICTIONARY.md) · [Protocol](docs/EXPERIMENT_PROTOCOL.md) · [Kết quả](docs/EXPERIMENT_RESULTS.md) · [Tái lập](docs/REPRODUCIBILITY_GUIDE.md) · [Leakage audit](reports/qa/DATA_LEAKAGE_AUDIT.md).
