# Independent Code Review — Phase 11

Ngày 28/11/2026, baseline Git `40ec6438123678d546519f24fe4de28ae630f840`. Review source, chạy oracle/perturbation và đối soát artifacts thực tế; không mặc định test cũ là đúng. “Independent” ở đây là kiểm tra công thức/chronology và tái lập ngoài output cũ, không phải chứng nhận của bên kiểm toán con người độc lập.

## Phát hiện và xử lý

| ID / mức | Bằng chứng, ảnh hưởng | Xử lý và trạng thái |
|---|---|---|
| QA01 High | `src/repositories/importer.py:60` kiểm hash-chain nhưng lặp qua `order_hashes` rỗng vẫn pass. Probe tạo journal hợp lệ không có đơn vẫn được legacy chấp nhận. Gate provenance thiếu chứng minh đủ 16×6 quyết định. Không thấy lỗi này xảy ra với run thật. | `src/qa.py::strict_journal`: đúng 18 events, business dates, timestamps, completion/parity, đủ IDs ở Week1–6, rỗng7–8, đúng96CSV/template/hash và không file dư. CLI import đi qua `validated_import`. Regression xóa orders/đổi date/thêm Week7 bị từ chối. **Đã chặn ở entry point hỗ trợ; legacy internal giữ nguyên.** |
| QA02 High | YAML ghi nhiều knob nhưng `scripts/train_models.py:31,61`, `src/model_training.py:22`, model factory hardcode seed2026/threads2/80trees/earlystop10/trainstep4/start52/OOF116–153. Đổi YAML có thể ghi metadata sai hành vi. Config canonical hiện khớp code, không ảnh hưởng score đã lưu. | Guard `validate_frozen_training_config` trong research audit và isolated runner từ chối sai canonical. **Contained, chưa tổng quát hóa frozen runner**; direct legacy command vẫn hạn chế. Muốn thay knobs phải có protocol/code version mới. |
| QA03 Medium | Importer v1 idempotent không so toàn bộ values khi số dòng giữ nguyên; integrity/FK/count không phát hiện UPDATE units. | Boundary mới so raw values, chạy full `_reconcile`, đối chiếu818metrics nguồn trước reuse. Regression UPDATE giữ count bị từ chối; CLI reuse thật có evidence riêng. **Đã sửa ở entry point hỗ trợ**, không sửa bytes importer v1 đang nằm trong DB provenance. |
| QA04 Medium | `dashboard/services/data.py::select`: empty DataFrame không có columns, filter store gây AttributeError. Tái hiện trang demand với Store0 và chỉ ngày test. | Trả empty copy trước khi truy cập column. AppTest kiểm tra thông báo “Không đủ lịch sử”, không exception. **Đã sửa.** |
| QA05 Medium | `src/forecasting.py:30`: ADI dùng tổng số tuần chia positive count dù raw missing; Phase4 reference cho ADI unknown. Probe fast=2, reference=NaN. Không có missing trong dữ liệu hiện tại. | `src/feature_panel_v2.py` sửa riêng theo raw missing cumulative. Bốn regression raw/mask×scale và future perturbation; so v1/v2 trên complete history. **Bản v2 đã kiểm chứng; frozen v1 chưa thay**, không ảnh hưởng published artifacts. |
| QA06 Medium | `scripts/train_models.py:72` tính SHAP trước final fit ở dòng75. Importance thuộc rolling cutoff11/03/2024/sample18/03, UI cạnh final metadata dễ hiểu nhầm. | Captions forecast/explain đọc fit_log và shap_rows, ghi rolling OOF H1 và ngày đúng. Test provenance cụ thể. **Đã sửa nhãn**, không tạo lại SHAP hoặc giả là final importance. |
| QA07 Medium | Global CatBoost với toàn bộ target pool bằng0 báo `All train targets are equal` (`constant_target_probe.json`). Baseline all-zero hoạt động; global pool thật không constant. | **Còn giới hạn hỗ trợ đầu vào.** Không âm thầm thêm fallback vào mô hình đã khóa. Cần constant-model contract/version riêng trước dùng dataset toànzero. |
| QA08 Low | Root README thiếu; khó dựng môi trường sạch và biết Git không chứa đủ binaries. | README/requirements-runtime/requirements-qa/repro guide được thêm, clean venv cài và full historical retrain thật. **Đã xử lý trong phạm vi Windows supplied bundle.** |
| QA09 Low | Tên `stockout_rate` frozen là tỷ lệ MissedSales>0, dễ lẫn cờ source hoặc endingzero. Code/report cần định nghĩa nhất quán. | Ghi rõ trong QA/KNOWN_LIMITATIONS; không đổi cột frozen. **Documentation clarification**, downstream phải dùng đúng định nghĩa. |
| QA10 Low | Compact research code, hints chưa đầy đủ, hardcoded dimensions; UI service gọi FrozenForecaster từ CLI;3deprecations. | **Còn nợ kỹ thuật**, chưa refactor frozen source để tránh thay phương pháp/hashes. Mypy28source không thay thế typecheck toàn repo; cần refactor có version/regression riêng. |

Không có Critical được xác minh trong phạm vi audit. High không còn đường đi sai qua boundary QA/import được hỗ trợ, nhưng legacy internal/direct training giữ hạn chế đã nêu; không gọi toàn workspace “không còn lỗi”.

## Coverage 25 lĩnh vực được yêu cầu

| Lĩnh vực | Kết luận và bằng chứng / giới hạn |
|---|---|
| 1 Architecture | Data→features→forecast→policy→engine→evaluation tách module, DB projection/UI services riêng; FrozenForecaster nằm trong script là coupling còn lại. |
| 2 Integrity | 599cặp/67stores/297products,94.043history+4.792test; raw keys/values, templates, full rows và checksums được đối soát, không fill/drop. |
| 3 Provenance | Manifest/pointer/source/model/selection evidence và journal kiểm tra lại; QA01/03 được chặn. Hash local chưa là signed upstream proof. |
| 4 Leakage | Cutoff/targets/rawflags/future perturbation; xem DATA_LEAKAGE_AUDIT. Không dùng test cho lựa chọn mới. |
| 5 Time-series validation | Expanding historical, initial117,38origins/40targetweeks; không random split. HPO trong training, policy tune/holdout có giới hạn exposure. |
| 6 Horizon | Target=origin+7h ngày, H1–H3; actual join lại dataset;1.297.434OOF rows đủ599mỗi origin/horizon. |
| 7 Stockout | Raw không đổi, unknown≠False, zero≠missing, imputation past-only; QA05 missingADI v2. Không chứng minh true lost demand. |
| 8 Training | 165bundle metadata/sample eligibility tính lại độc lập, target≤cutoff, train schema; clean fullretrain khớp. QA07 constant global pool chưa hỗ trợ. |
| 9 HPO | 2COMPLETE/family, selected params bằng nhau khi rerun; budget nhỏ/QA02 không coi là optimizer tổng quát. |
| 10 Conservation | End=previousEnd+receipts−served, served=min(available,demand); DB76.672rows và test hand calculation. |
| 11 Lead time | Đặt đầu k, nhận đầu k+2; sentinel độc lập cho lost[3,3,0,1], receipts[0,0,5,0]. L0/1/2/3, review2 có tests. |
| 12 Inventory position | On-hand+toàn bộ pipeline, absolute arrival schedule, không double count; các policy projected mô phỏng leadtime lost-sales. |
| 13 Lost sales | max(demand−available,0), không chuyển backlog; conservation và regression zero/stockout/arrival. |
| 14 Costs | Holding0,2×ending,shortage1×lost; setupW1–2 riêng,scoreW3–8; costDB/formulas/parity kiểm lại. |
| 15 Official parity | 16savedorder sets,47.920cells/set,0quantity/cell mismatch; cost atol1e−9/rtol0; không policy tuning mới. |
| 16 Official isolation | Freeze before accepted replay, decisions-before-reveal đủ96files. Prior benchmark exposure và aborted run vẫn công khai. |
| 17 Reproducibility | Newvenv+Git archive/frozen overlay+sourcebundle chạy data/baseline/train/evaluate, max prediction diff0; không bareclone/crossplatform. |
| 18 Metrics | 192MAE/RMSE/WAPE/Bias checks; MASE denominator trainingprefix; pinball/calibration supplemental; zero denominator undefined. Stockout_rate definition cần chú ý. |
| 19 Database | SQLite integrityok/FK0,372artifacthashes,1.502.292forecasts và values nguồn;818metrics provenance; QA03 bổ sung boundaryreuse. |
| 20 Dashboard | 12pages/AppTest, real28interactions/6downloads, missingartifact/results/emptyselection; chưa browser visual rerunPhase11. |
| 21 Security | Loopback testserver, readonlyDB, trustedjoblib, parameterizedvalues; local pattern scan không có hits. Không CVE/pentest/publicdeployment certification. |
| 22 Dependencies | Pin direct+transitiveconstraints, pipcheck hai venv, fresh install thật; chưa wheelhash/offline/crossplatform. |
| 23 Errors | Missingfiles failclosed, UI info/errors, noconstantfakefallback; QA runner nonzero cho failed/skipped. Timeout/legacy exceptions vẫn cần đọc logs. |
| 24 Maintainability | Existing regression tests và module boundaries tốt cho scope; QA10 debt/type coverage và dimensions cố định chưa xóa. |
| 25 Reports vs code | Đối chiếu score4334EUR, fit/sample/metrics/dimensions; sửa importance wording, định nghĩa stockout_rate, README. Không coi báo cáo cũ là independent oracle. |

## Ảnh hưởng đến kết quả và phiên bản

Không thay `reference/`, model binaries, DB, canonical results hoặc source frozen. Không retune, không phát sinh proposed orders mới, không cập nhật canonical latest/manifest. QA replay là same-orders simulator diagnostic. Chưa có bằng chứng lỗi cần hủy run `20261127T195727_7863611b`; những hạn chế missing/constant/ignoredknobs ảnh hưởng tổng quát hóa API, không xảy ra với canonical configuration/data.

Nếu chuyển featurev2 vào training hoặc sửa frozen knobs, phải có protocol/version mới và historical validation mới; test đã quan sát nên không gọi kết quả tiếp theo là độc lập chưa thấy. Giữ aborted run `20261127T195213_368dcc4b` và lý do kỹ thuật đã công bố ở Phase8. QA không sửa dữ liệu/chi phí để ép khớp benchmark.
