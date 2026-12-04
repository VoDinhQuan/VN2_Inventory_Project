# Các profile kiểm thử và cách tái lập

Baseline ứng dụng `b3712b1c`. Không đổi source nghiên cứu/UI/guard/tests gốc để chốt release. Bằng chứng release mới tại `reports/final_release/20261204_b3712b1c/`; bằng chứng tiếp quản trước đó giữ nguyên tại `reports/antigravity_redesign/takeover_20261204/`.

| Profile | Trạng thái | Bằng chứng và giới hạn |
|---|---|---|
| Full snapshot V1, current UI | PASS, 336 pass, 0 fail/error/skip | `frozen_reference_final/tests.xml` + `execution.json` cũ. Release đối chiếu XML/collection và SHA source thực thi; không tuyên bố vừa chạy full suite mới |
| Full root trực tiếp | FAIL, 333 pass, 2 fail, 1 error | `full_tests.xml` cũ, 336 outcomes. Hai UI files làm reference20 thay18. Không sửa/skip frozen guard |
| UI regression hiện hành | Chạy mới trong release | `live_ui_tests.xml` và `live_ui_execution.json`; kết quả thật tại QA_REPORT release |
| CLI inventory release | Chạy mới riêng | `release_tests.xml`, bảy trường hợp trong temporary sandbox; không cộng vào 336 tests cũ |
| Browser release | PASS sau sửa đồng bộ harness riêng | `browser_final/checks.json`; giữ thất bại đầu, probe và diff; không chỉnh ứng dụng |
| Database/registry/source | Kiểm chỉ đọc trước/sau | `database_checks.json`, preservation JSON, CSV/experiment reconciliation |

## Vì sao giữ `reference/ui/`

Không thể coi di chuyển là chỉ chỉnh tài liệu: hai đường dẫn đã có trong protected baseline, bản thiết kế của Antigravity, runner `scripts/run_ui_acceptance.py` và browser harness `scripts/check_antigravity_takeover.py`. Đổi vị trí làm các bằng chứng/công cụ không còn truy cập cùng tài sản tại đường dẫn đã ghi. Vì vậy giữ nguyên theo yêu cầu của release và công khai giới hạn root. Không sửa manifest gốc để chấp nhận 20, không tăng expected18, không bỏ test.

Profile snapshot xác minh đủ 18 original SHA, chỉ chấp nhận đúng hai UI additions đã khai báo, rồi **copy byte-exact** source/tests/DB/artifacts sang workspace độc lập có đúng reference nghiên cứu. Guard và tests chạy nguyên bản. Browser kiểm trực tiếp ứng dụng live có UI assets. Đây là hai môi trường kiểm khác nhau, không phải root đã xanh.

## Chạy lại khi cần

Giữ source ổn định trong lúc full snapshot chạy. Chọn output mới, không ghi đè run cũ. Snapshot cần dung lượng cho một bản sao DB/models/results và Git local; không phải cài sạch. Lệnh có thể chạy lâu; không cần chạy để demo website.

```powershell
.venv/Scripts/python.exe -X utf8 scripts/run_ui_acceptance.py --baseline reports/antigravity_redesign/takeover_20261204/protected_before.json --output reports/antigravity_redesign/ACCEPTANCE_RUN_MOI
```

Browser release dùng bản harness có chờ state thay vì thời gian cố định tại legend Plotly; các assertion giữ nguyên:

```powershell
.venv/Scripts/python.exe -X utf8 reports/final_release/20261204_b3712b1c/browser_harness.py --output reports/final_release/BROWSER_RUN_MOI --widths 1440 --interactions
```

Lệnh kiểm trực tiếp root dưới đây **hiện dự kiến fail** ở frozen reference/import, không dùng làm tiêu chí demo đã đạt:

```powershell
.venv/Scripts/python.exe -m pytest tests audit_tools/phase13_1/tests -q
```

Source legacy, model/policy và findings khoa học không được thay đổi trong release. Các warnings V1 và các hạn chế độc lập nghiên cứu giữ nguyên. Không coi các lần kiểm lại cùng orders/outputs là dữ liệu kiểm thử khoa học mới.
