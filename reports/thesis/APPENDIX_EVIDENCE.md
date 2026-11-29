# Phụ lục. Truy vết kết quả và phần chưa hoàn thành

## A. Dữ liệu và đặc trưng

Source gốc: `reference/vn2_original/vn2-inventory-competition/`; số liệu historical: `reports/eda/summary.json` và các bảngEDA, đối chiếu Data Audit. [Data Dictionary đầy đủ](APPENDIX_DATA_DICTIONARY.md) giữ nội dung kiểm định nguồn; [Feature Dictionary](../../docs/FEATURE_DICTIONARY.md) phân biệt target/proxy/features. Master không có effective dates; static hierarchy là giả định chưa xác minh theo lịch sử.

## B. Forecast và policy

Historical OOF/metrics nằm ở `results/baselines/` và `results/forecasting/`, hyperparameters trong selected_params.json, policy tune/evaluation trong `results/policy_validation/`. Không dùng cost của40tuần/20tuần để so trực tiếp score6tuần. Tables của bản thảo được trích từ các file này theo selector công khai, không dùng số trong bài báo làm kết quả của đồ án.

## C. Official Test và provenance

Accepted run: `results/official_test/20261127T195727_7863611b`. Manifest SHA `4cc0ccb72f540795f6dd13794a21f0126c00a9ee7b53b264c7cc312fe2c03f9b`. Aborted run kỹ thuật `20261127T195213_368dcc4b` giữ nguyên. [Báo cáo leakage](../qa/DATA_LEAKAGE_AUDIT.md) và [kết quả chi tiết](../../docs/EXPERIMENT_RESULTS.md) giải thích prior exposure/correction. Phase12 không phát sinh quyết định mới hoặc sửa artifacts.

## D. Phần mềm và QA

[Schema vật lý](database_schema.sql) copy đúng `database/schema.sql`; ERD/DFD/activity/sequence có sourceMermaid. [QA](../qa/TEST_REPORT.md), [limitations](../../docs/KNOWN_LIMITATIONS.md), [reproducibility](../../docs/REPRODUCIBILITY_GUIDE.md) ghi phạm vi tests/smoke/cleanretrain thật. Bản thảo dẫn sốtests theoPhase11; kết quả documentvalidationPhase12 ở [VALIDATION.md](VALIDATION.md).

## E. Câu hỏi nghiên cứu và nguồn kết luận

**BảngA.1. Ma trận RQ–nguồn kiểm tra**

| RQ | Nội dung bằng chứng | Artifact chính | Kết luận ở |
|---|---|---|---|
| RQ1 | Zero/flags/segmentation/quality | reports/eda/summary.json,counts_demand_segment.csv,DataAudit | Chương3/7 |
| RQ2 | Cùng origin/target/SKU,accuracy theoH/model | results/forecasting/metrics_overall.csv,metrics_horizon.csv,OOF | Chương6/7 |
| RQ3 | Raw/mask,scaling,policy contrasts | results/ablation/20261127T195727_7863611b/official_ablation.csv | Chương6/7 |
| RQ4 | Cost,fill,holding/shortage trêncùngscope | results/official_test/20261127T195727_7863611b/comparison.csv | Chương6/7 |
| RQ5 | Tái lập/phầnmềm/provenance | reports/qa/isolated_reproduction.json,tests.xml,database.json,agent_smoke.json | Chương5–7 |

Nguồn: protocol/code/artifacts dự án, không là nguồn học thuật bên ngoài. Kết luận không vượt phạm vi/giới hạn của từng phép kiểm.

## F. Chưa có kết quả hoặc chưa nghiệm thu

Monte Carlo/scenario joint dependence/convergence; so ML đầy đủ cho weighting/imputation; tập kiểm thử mới chưa quan sát; bootstrap CI/significance; ground truth nhu cầu tiềm ẩn; production security/load/SLA; template và duyệt của trường; PPTX/PDF đã dàn trang và thời gian nói thực. Không dựng bảng giả cho các mục này. Hướng phát triển ở Chương7 không là kết quả đạt được.
