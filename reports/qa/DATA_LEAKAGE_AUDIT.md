# Data Leakage Audit — Phase 11

Ngày 28/11/2026. Phạm vi: source/data/protocol/OOF/frozen artifacts/database và perturbation tests. Đây là bằng chứng kỹ thuật trong workspace, không chứng minh chưa từng có quan sát bên ngoài hay chống được người sửa đồng thời toàn bộ code/hashes.

## Quy ước kiểm tra

`forecast_origin` là tuần quan sát cuối đã biết; `target_week=forecast_origin+7×horizon ngày`, H1/H2/H3. Official đặt hàng ở đầu tuần k dùng context hết k−1, đến đầu k+2. Origin và decision week không được coi cùng chỉ số. `fit_cutoff≤forecast_origin`, tất cả training targets≤fit_cutoff, imputer/scaler/encoder chỉ biết prefix thích hợp.

Lịch sử157tuần,94.043quan sát,599cặp. Validation cuối40targetweeks,38origins116–153 để cả ba horizon không vượt lịch sử. HPO origins100/108, targets muộn nhất111, nằm trước outer validation origins116. Đây là temporal inner validation, không random split. Model refit block12, không fit lại trên future validation labels tại origin trước đó.

## Kết quả kiểm tra

| Điểm kiểm | Evidence và đánh giá |
|---|---|
| Data layer | History loader trả lịch sử riêng; test cần opt-in. Audittest schema/domain không đưa distribution vào historicalfeatures. QA đọc actualtest chỉ để đối soát/parity hậu nghiệm. |
| Raw / missing / zero | Không biến missing thànhzero; rawpreserved. Flagunknown không phảiFalse. Truezero/censoring không thể phân biệt hoàn hảo từ sales/flag. |
| Stockout | Suspected censored khi schemaflag cho phép; masking/weighting và pastdonors không đọc flagrealizedfuture. Không có flags mới ở vòngtest thì unknown. |
| Features | Lag/rolling/calendar/trend/intermittent/hierarchy chỉprefix; dynamic scaling asof, không fit scaler toàn157tuần vào origincũ. Cross-series hierarchy aggregation chỉ dùng dữ liệu đồng thời đã biết. |
| Labels | ActualOOF join theo Store/Product/targetdate khớp nguồn, khôngtrùngkeys; toàn599cặp mỗi model/origin/horizon, không loại SKUkhó. |
| Cutoff training | Độc lập dựng eligible training rows theo targetcutoff/mask cho165bundles; sốlượng/params phù hợp metadata. MASE scale từ trainingprefix, không lấy realizedtargets. |
| Categories | Schema inner fit trên earlytrain, final schema trên toàncutoff sau chọniteration; unknown category có test. Warning Pandas4 là nguy cơ tương thích tương lai, không chứng cứ futurevocabfit. |
| Segment labels | Reporting toànlịch sử không làm labelmodeling; modeling metrics dùng nhãn asoforigin. MetadataMaster tĩnh thiếu effective dates là giả định chưa kiểm chứng được. |
| Predictions | 546.288baseline+751.146ML/quantile OOF, targetalign/cutoff/finite/nonnegative và coverage được kiểm lại; cleanretrain cho predictiondiff0. |
| Metrics | MAE/RMSE/WAPE/Bias tính lại192checks; MASEprefix/zerodenominator; pinball/calibration/order quantiles kiểm supplemental. Không đo latent demand accuracy. |
| Policy selection | Historical20tuần tune/20tuần evaluation, chungwarmup/demandpath. Holdoutpolicy đã được nhìn trong EDA/ML; không gọi là untouched statistical holdout. Không chọn lại trongPhase11. |
| Official freeze | Manifest/model/source/selection hashes xác minh; journal đủ8commit/reveal pairs,96submissions trước reveal và2completion events. Phát hiện legacyvacuouscheck đã chặn ở verifier/importboundary mới. |
| Official future flags | Các mode available/frozen flags được phân biệt; flagsfile chứa tương lai nhưng asofcut theoorigin; EXP08N dùng frozenflags. Không lấy realized future inventory làm forecastinput. |
| Dashboard | What-if historical MA26 có warmup riêng, nhãn hypothetical, không tuneofficial. Inference filter khôngfit, missingartifact khôngtạo modelthaythế. |

Future perturbation thực chạy ở `test_features_leakage.py::test_future_perturbation_all_prediction_inputs`, `test_no_new_official_flags_scenario_without_reading_test`, `test_backtesting.py::test_same_alignment_and_future_perturbation`, inference tests và regressions mới `test_missing_adi_v2_matches_reference_and_is_future_safe` (raw/mask×scaling). Thay sales/flags sau cutoff rồi so features/preprocessing/scale/predictioninputs trước cutoff; tests nằm trong full218passed ở hai environments. Đây là test trên các tình huống cụ thể, không formal proof cho mọi input.

## Phát hiện cần phân biệt với leakage

Fast ADI v1 không giữ unknown khi rawmissing là **sai contract missing**, không đọc tương lai; sửa ở featurev2, không thay frozenmodels. Quan hệ v1/v2 trên dữ liệu đầy đủ được kiểm riêng. ImportanceSHAP rolling được gắn nhãn sai ngữ cảnh final dễ làm báo cáo hiểu nhầm; UI đã ghi rollingversion, không thay forecast. Các knobYAML bịhardcode là reproducibility/configurationissue, canonicalvaluesđúng; guard mới chặn lệchconfig.

## Mức độc lập của Official Test

Phase2 original benchmark/parity đã xem test; Phase8 giữ abortedrun `20261127T195213_368dcc4b` do nhánh frozenflags trước acceptedrun `20261127T195727_7863611b`. Accepted manifest có SHA `4cc0ccb72f540795f6dd13794a21f0126c00a9ee7b53b264c7cc312fe2c03f9b`. Những exposure này ngăn tuyên bố test hoàn toàn chưa thấy. Không tìm bằng chứng pipeline chọnparams từtest trong các artifact/config đã đối chiếu, nhưng hash-chain local không đủ chứng minh lịch sử tư duy/người dùng.

Phase11 chỉ replay cùng bộ order để so simulator và đọc saved results cho QA. Không gọi forecastpolicy để tạo ordertestmới, không chạy optimization theo test, không đổi scores/manifest. Không cần “test lại để sửa metric đẹp hơn”. Bất kỳ phương phápv2 thực nghiệm tiếp theo phải công khai prior test exposure, version/protocol/thayđổi và giữ phiên bản cũ.
