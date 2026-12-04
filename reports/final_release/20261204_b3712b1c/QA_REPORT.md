# Nghiệm thu Graduation Release — 05/12/2026

Kết luận: **PASS trong profile chức năng local đã thử; PARTIAL PASS cho khả năng bàn giao/tái lập toàn diện. Root full suite vẫn FAIL.** Không gộp các kết luận này thành chứng nhận production hoặc bảo vệ. Baseline `b3712b1c`, đúng nhánh; phiên bắt đầu 04/12 và hoàn tất 05/12, giữ run ID.

## Kết quả mới chạy trong release

| Nhóm | Kết quả thực tế | Bằng chứng |
|---|---|---|
| UI regression | 44 pass, 0 fail/error/skip; subprocess exit0, 35,80 s | `live_ui_tests.xml`, log, `live_ui_execution.json` |
| CLI kiểm inventory | 7 pass, 0 fail/error/skip; exit0 | `release_tests.xml`, log, `release_checks_execution.json` |
| Mypy | PASS một CLI mới | `types.log` |
| Dependencies | pip check0; runtime constraints dry-run/no-index0 trong venv hiện có | `dependencies.log`, `runtime_requirements.log`; không phải cài sạch |
| Browser live | 6 trang, 1440×900, 15 plot instances có traces, 45 thao tác, không JS error/overflow/clipped KPI; subprocess exit0, 117,82 s | `browser_final/checks.json`, `browser_final_execution.json`, screenshots |
| CSV downloads | 12 file không rỗng; history/forecast/comparison/inventory/orders khớp SQL; CSV599 đúng lượng và template, bản lọc rỗng giống bản đầy đủ | `csv_verification.json`, `verify_exports.py`, `browser_final/downloads/` |
| Database | integrity_check=ok, foreign_key_check rỗng; 372 artifacts đủ và đúng hash | `database_checks.json` |
| Số học | 16 configurations đối chiếu SQL với canonical; max abs difference 4,547473508864641e−13 | `experiment_reconciliation.json`, `build_report.py` |
| Sơ đồ | 4 Mermaid parse/render local, không browser error; xuất SVG/PNG | `diagram_checks.json`, `render_diagrams.py` |
| Toàn vẹn | SHA trước/sau đối chiếu các tài sản nghiên cứu, UI, source và evidence cũ | `preservation_before.json`, `preservation_after.json`; số cuối ở RELEASE_REPORT |
| Bản bàn giao | Inventory từng file/byte/SHA và verifier chạy thực tế | `offline_files.json`, `offline_verification.json`; chưa phát hành gói chứa tài sản bên thứ ba |

Browser kiểm đủ global Store/Product phụ thuộc, persistence và reset; ngày/empty history; H1/H2/H3 ở overview, năm model forecast, origin/lookback và CSV; tab5/tab16, bốn sort options, runtime/SHAP selector; model/snapshot/search/CSV tồn kho; tuần orders, positive/search rỗng, CSV đủ template, click dòng Product182, policy nâng cao và help. What-if browser kiểm form có thật; AppTest trong profile44 kiểm chức năng mô phỏng lịch sử riêng. Không chạy lại Official Test hoặc tạo đề xuất nghiên cứu mới.

Đã xem trực quan cả sáu ảnh cuối. Giữ kiểu Antigravity; không sửa UI. Header60px, native filters, bảng/giải thích không bị cắt trong phạm vi thử. Server log browser_final không có WARNING/ERROR/Traceback. Cảnh báo MemoryCacheStorageManager trong log harness đến từ import service ngoài Streamlit runtime, không phải server đang chạy.

## Bằng chứng full suite kế thừa, được kiểm lại

- **Snapshot336 PASS:** XML có336 testcase ID duy nhất, không failure/error/skip; collection đúng tập ID, execution exit0 và không thay file trong lúc test. SHA tất cả file thực thi/config/CSS/schema trong snapshot vẫn khớp workspace. `test_evidence_reconciliation.json` ghi phép kiểm. Release không nói full suite vừa chạy lại.
- **Root FAIL:** 333 pass, 2 fail, 1 error, 0 skip. `test_reference_checksums_match_phase0`, `test_failed_import_rolls_back` và fixture của `test_real_import_values_costs_and_idempotence` bị reference guard chặn do20 thay18. Giữ XML/log gốc, không sửa tests/manifest/source guard.
- Không di chuyển UI design files: `protected_before.json`, các công cụ browser/snapshot và báo cáo đã gắn đường dẫn này. Rà soát giữ nguyên theo fallback được người dùng chỉ định. Lệnh tái lập chuẩn ở `docs/release/TEST_PROFILES.md`.

## Lượt thất bại và sửa QA cần thiết

`browser/` là lượt đầu: sáu trang chụp được nhưng assertion legend ở thời gian chờ450ms fail. Ảnh failure cho thấy trace đã ẩn sau assertion. `legend_probe.json` ghi trước click/100ms chưa đổi, sau các mốc chờ tiếp theo chuyển sang `legendonly`. Đây là cập nhật bất đồng bộ của Plotly; không đủ căn cứ coi tính năng legend hỏng.

Bản `browser_harness.py` riêng trong run chỉ đổi ROOT vì vị trí file và hai fixed sleeps thành wait_for_function có timeout10s cho chính trạng thái cũ; giữ nguyên hai assertion và thao tác click. Diff ở `browser_harness.diff`. Chạy lại đạt45 actions, legend ẩn/hiện thật. Harness gốc và evidence cũ giữ SHA. Không sửa test để chấp nhận sai kết quả, không che lượt fail.

CLI mới được thử thật qua subprocess trong temporary sandbox: valid, empty, missing, modified, duplicate, traversal, totals mismatch. Không tạo file thử trong research source. Verifier kiểm schema/path/size/hash/totals và SQLite chỉ đọc; không unpickle bundle hoặc thực hiện train/import.

## Giới hạn chưa nghiệm thu

Windows/Python3.11.9, Streamlit1.67.0, Chrome headless hiện có. 1280/1920 desktop dựa bằng chứng baseline trước release; release mới thử1440. Không kiểm mobile/tablet, projector thật, đa người dùng, accessibility/bảo mật public đầy đủ. Cài sạch và wheelhouse offline mới chưa thực hiện. Không thử browser bị chặn hoàn toàn network; icon/font cần thử trên máy nhận. Literal double-click/pause launcher chưa tự động kiểm; lệnh entry tương ứng đã chạy thật.

Chưa có căn cứ giấy phép tái phân phối mọi raw/PDF/code/dependency; chỉ chuẩn bị inventory, không đóng gói/phát hành public. Findings khoa học và lịch sử Official Test exposure giữ nguyên. Nghiên cứu/thesis gốc, models, policies và dữ liệu không thay; chưa xử lý chúng bằng release này.
