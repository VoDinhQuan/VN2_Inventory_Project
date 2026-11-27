# Hướng dẫn tái lập và kiểm tra provenance

Ngày 28/11/2026. Dùng Python 3.11.9 Windows; hướng dẫn cài môi trường sạch trong README. Mọi đường dẫn lệnh được hiểu từ project root. Không cần activate venv nếu gọi đúng executable.

## 1. Chuẩn bị bộ tài sản

Giữ bản copy read-only của `reference/`, model artifacts, results và manifest. Git chỉ chứa phần code/config/tài liệu và một phần bằng chứng; không giả định clone chứa toàn bộ dữ liệu. `VN2_DATA_DIR` trỏ thư mục CSV gốc theo `src/config.py`; `VN2_DB_PATH` trỏ DB (đường dẫn tương đối được tính từ root). Để tái lập canonical checksums, khuyến nghị giữ nguyên layout bàn giao và không đặt hai biến này sang bộ dữ liệu khác.

```powershell
.venv/Scripts/python.exe --version
git rev-parse HEAD
git status --short
.venv/Scripts/python.exe -m pip check
.venv/Scripts/python.exe -X utf8 scripts/run_all_checks.py
```

Không bỏ qua lỗi hash. Manifest canonical là `results/official_test/20261127T195727_7863611b/manifest.json`, SHA-256 `4cc0ccb72f540795f6dd13794a21f0126c00a9ee7b53b264c7cc312fe2c03f9b`. `latest.json` phải trỏ đúng manifest; artifact checksums được đối chiếu với source/config/model/reference và các kết quả đã lưu. Baseline code trước QA: Git `40ec6438123678d546519f24fe4de28ae630f840`. Phase11 thêm boundary/version mới, không thay source frozen.

DB gốc: 702.697.472 bytes; SHA-256 `3d2c374a32bc3bdbdc9f774a4e68f63b20607a8f97d0356e8f8a60d3c3e5d4c7`. Dữ liệu tương đương khi rebuild DB không bắt buộc có binary hash giống nhau: thời điểm import/WAL/physical layout có thể khác. Cần kiểm tra keys/values, constraints, nguồn và metric; không chỉ số dòng.

## 2. Chạy historical pipeline trong sandbox

Tạo venv mới theo README, cài `requirements-qa.txt`, rồi gọi `scripts/reproduce_isolated.py` bằng executable dự án, truyền executable mới qua `--python`. Script không xóa hoặc ghi đè sandbox cũ. Nó lấy Git archive local, overlay đúng bytes source frozen đã đối chiếu SHA, copy nguồn vào sandbox rồi gọi Data Audit → baseline → train → evaluate. Không tự chạy Official Test hay policy selection mới.

Lần Phase11 đã thực chạy trên venv độc lập `reports/qa/clean_env` (`include-system-site-packages=false`), sandbox `reports/qa/work/reproduce_91310bb3c8`. Kết quả:

| Stage | Exit code | Thời gian thực (giây) |
|---|---:|---:|
| Data Audit | 0 | 11,12 |
| Baseline | 0 | 57,47 |
| Train ML | 0 | 500,14 |
| Evaluate | 0 | 12,28 |

Tổng script 583,01 giây. So sánh đủ 546.288 baseline OOF và 751.146 ML/quantile OOF, keys/actual bằng nhau, max absolute prediction difference **0** (ngưỡng đặt trước 1e−9). Selected hyperparameters bằng nhau; supplemental check xác nhận 2 COMPLETE trials mỗi family. Không yêu cầu bytes joblib bằng nhau vì serialization có metadata thời gian/ID. Evidence: `reports/qa/isolated_reproduction.json`, `clean_environment.json`, `supplemental.json`; logs đầy đủ giữ trong sandbox ignored. Không gọi đây là bare-clone/offline/cross-platform reproduction.

Kiểm tra đầu vào không đổi bằng `baseline_inputs.json`, `runs/*/input_snapshot.json` và `immutable_inputs` của runner. Kết quả original không bị thay bởi retraining sandbox. Nếu một stage fail/timeout, đọc log và không suy diễn stage sau đã chạy. Sandbox mới có thể cần nhiều dung lượng; chỉ xóa sandbox sau khi lưu bằng chứng và tự xác minh đúng đường dẫn.

## 3. Cấu hình và dữ liệu theo thời gian

- Initial history 117 tuần, 40 target weeks validation, 38 origins 116–153 để đủ H1–H3 cùng calendar. Toàn bộ 599 cặp giữ nguyên; không random split.
- HPO trong historical training, 2 trials/family, timeout mềm 180 giây; refit block12, final fit đến hết lịch sử. Early stopping nội bộ tách theo target time. Không chọn tham số bằng Official Test.
- Frozen runner v1 hardcode một số knobs. `validate_frozen_training_config` bảo đảm cấu hình canonical trước sandbox/QA; không được chỉ sửa YAML rồi báo đã dùng seed/tree/origin mới. Cần code/protocol/version mới và validation lại nếu muốn thay.
- Feature v2 cho missing ADI là sửa phiên bản riêng, chưa được đưa vào frozen runner. Khi áp dụng nguồn có missing phải dùng contract explicit; không tự fill zero.
- In Stock trong file chứa tương lai; training/inference phải as-of cutoff. Không có flag mới thì giữ unknown, không đoán False/True từ realized tương lai.

## 4. Kiểm thử và đọc evidence

`run_all_checks.py` chạy worker read-only, pip check, mypy 28 source QA/dashboard, pytest và localhost Streamlit smoke; output thư mục mới, nonzero exit nếu fail/skip. Kiểm tra `summary.json`, `tests.xml`, log và status từng bước, không chỉ dòng console cuối. `--skip-tests`/`--skip-dashboard` hữu ích debug nhưng không chứng minh acceptance. Runner không mặc định retrain; full retrain là lệnh sandbox riêng.

Các legacy scripts `verify_forecasting.py`, `verify_policy_results.py`, `verify_simulator.py` có ghi report/output tại đường dẫn cố định. Không dùng chúng để kiểm tra workspace frozen tại chỗ. Dùng QA runner mới hoặc bản copy cô lập. Tương tự, các pipeline script cũ có thể ghi đè results.

`check_supplemental.py` trong `reports/qa/` kiểm tra notebook schema/syntax, pinball/calibration, quantile ordering, số trial tái lập và equivalence feature v1/v2 trên lịch sử đầy đủ. Nó cần sandbox của lần tái lập đã ghi trong JSON; chưa phải generic package command cho mọi máy.

## 5. Official Test và thay đổi phiên bản

QA Phase11 replay cùng **96 file đơn đã lưu**, 16 experiments, để so simulator; không ra quyết định mới, không thay weights/hyperparameters/policy và không cập nhật canonical manifest. Hash-chain là dấu vết local, không là chứng thực độc lập bên ngoài. Prior exposure và aborted run Phase8 được giữ trong báo cáo leakage/limitations.

Nếu phát hiện lỗi ảnh hưởng dự báo/đơn/score, giữ nguyên run cũ, lập issue với đường dẫn/hash/version, mô tả ảnh hưởng, tạo protocol thay đổi trước chạy lại và gắn nhãn test đã được quan sát. Không ghi đè `latest` hoặc trình bày rerun như test mới độc lập. Phase11 hiện không cần rerun quyết định Official Test.

## 6. Database và ứng dụng

Tạo DB mới/import theo README; `--include-validation` cần để tái tạo đầy đủ OOF registry. CLI mới kiểm tra journal đủ experiment×tuần, file submission đúng template, raw observations và full fact reconciliation trước reuse DB đã import; core importer legacy không là API public khuyến nghị. Chạy app local, không bật Agent API ngoài phiên test, không load joblib không tin cậy. DB/training là hai lớp riêng, không gọi dashboard để tạo kết quả thiếu.

Chưa tái dựng toàn bộ policy optimization, Official Test tuần tự, mọi notebook execution, browser screenshot hoặc import DB mới từ đầu trong venv sạch ở Phase11. Các bước này có bằng chứng phase trước và được đối soát/replay theo phạm vi cụ thể, không gộp thành full end-to-end rerun mới.
