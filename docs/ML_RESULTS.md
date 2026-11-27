# Kết quả thực nghiệm ML — Phase 6

Kết quả tính trực tiếp từ results/forecasting/, không sao chép từ nghiên cứu tham khảo. Protocol PHASE6_PROTOCOL.md được hash trước chạy. Chỉ historical157tuần, inner tuning nằm trong117tuần đầu; OOF38origins×599SKU×3horizons giống Phase5. Không dùng Official Test để lựa chọn.

## Point forecasting — pooled H1–H3

| Mô hình | MAE | RMSE | WAPE | Bias |
|---|---:|---:|---:|---:|
| LightGBM raw, không scale |2,0969|7,6590|63,34%|−0,0709|
| LightGBM raw, scale |2,0590|7,1366|62,19%|0,1539|
| LightGBM mask, không scale |2,1208|7,6645|64,06%|−0,0134|
| LightGBM mask, scale |2,0692|7,2778|62,50%|0,0969|
| CatBoost raw, không scale |2,1410|7,5678|64,67%|−0,0336|
| CatBoost raw, scale |2,0270|7,1000|61,23%|0,0588|
| CatBoost mask, không scale |2,1309|7,5411|64,37%|−0,0291|
| CatBoost mask, scale |**2,0189**|7,0499|60,99%|0,0256|
| SBA baseline |2,0355|7,4063|61,49%|−0,1634|
| Seasonal Naive baseline |2,3993|**6,7989**|72,47%|−0,1089|

Mỗi model68.286forecast-target pairs; cùng keys và actual_sum226.061, có lặp target qua horizons/origins nên không phải68.286quan sát độc lập. CatBoost mask+scale giảm pooledMAE0,8127%soSBA, nhưng chưa có kiểm định significance, chỉ một seed. Seasonal Naive vẫn tốt hơn mọi pointMLvềRMSE. Không gọi ML thắng tất cả chỉ số.

| Horizon | CatBoost mask+scale MAE | LightGBM raw+scale MAE | SBA MAE |
|---|---:|---:|---:|
|H1|1,9563|1,9740|2,0092|
|H2|2,0054|2,0299|2,0422|
|H3|2,0951|2,1730|2,0550|

LightGBM tốt nhất **chưa vượt SBA pooledMAE**, dù H1/H2tốt hơn. CatBoost pooledMAE thắng nhẹ nhưng H3vẫn thuaSBA. H3có tập targetdates khácH1do boundary protocol; không suy RMSEgiảm ởH3thành forecasting xa dễ hơn. Chưa đo inventory performance của các modelMLởphase này.

## Masking và scaling

Scaling cải thiện pooledMAEởcả4cặp family/method trong thí nghiệm này. Masking giúpCatBoostnhưng làmLightGBMkém hơn ởcả2trườnghợp scaling. Vì vậy không kết luận stockout handling luôn cải thiện. Raw cũng có lịch sử stockout features, so sánh này chủ yếu kiểm tra effective lag/target masking. Masked labels bị loại khỏi train loss; OOFkhông bỏ bất kỳ SKU hoặc target khó nào. Mỗi model/horizon/origin đều599dòng, đã assert trong verify_forecasting.py.

Nguyên nhân khả dĩ khi chưa vượt baseline: ngân sách80cây/2trials hạn chế, sampletrainingorigins cách4tuần và refit12tuần thay vì weekly, rawsales bị censor, smoothing/regularization khó bám spike. Đây là giả thuyết dựa thiết kế và residual, không phải kết luận nhân quả. Không tiếp tục tune sau nhìn OOFđể ép thắng.

Tham số khóa: LightGBMnum_leaves15, CatBoostdepth5, learning_rate0,09983034563220446cho cảhai; randomseed2026,2threads. Hai studyOptuna có2trials mỗi study, timeout180s/study. Earlystop pointmodels chọn1–80iterations tùy variant/horizon/block; ghi đủ trong fit_log.csv và learning_curves.json. Final models fit lịch sử sau khóa params, chưa predict8tuần test.

## Quantile regression và crossing

130/68.286vector(≈0,1904%)crossing trước sửa; sau rearrange còn0. Mỗiq/hcó22.762dự báo. Bảng sau dùng prediction đãrearrange; raw được lưu và chấm riêng trong quantile_calibration.csv.

| q | Pinball H1 / H2 / H3 | Coverage H1 / H2 / H3 |
|---|---|---|
|0,1|0,3269 / 0,3197 / 0,3230|36,79% / 37,81% / 37,89%|
|0,5|0,9833 / 0,9962 / 1,0040|49,24% / 51,70% / 55,45%|
|0,9|0,7648 / 0,7263 / 0,6903|87,22% / 88,50% / 91,10%|

q0,1coverage cao vì discrete sales và nhiều0, cộng thêm model misspecification; không gọi là calibrated chỉ vì không crossing. Coverage q0,9H1dưới90%trong OOF; không có bảo đảm service level khi chuyển sang inventory. QuantileparamsreusepointLightGBMstudy để giới hạn compute, chưa có tuning pinball riêng. Không chọn lại quantiles từ officialtest.

## Residuals, pattern và trường hợp lỗi lớn

CatBoostmask+scaleH1MAEtheopattern: Erratic7,7062;Intermittent1,1814;Lumpy1,4277;Smooth4,8520. Đây là nhãn fit riêng tại origin, không descriptive toàn kỳ. Không so trực tiếp các nhóm khác scale để kết luận group nào dễ hơn, cần đọc cùng volume/error distributions. metrics_pattern.csv có đầy đủmodel/horizon/group.

Worstcase: Store61/Product124, origin06/11/2023,target13/11/2023,H1actual492; LightGBMmask/no-scale dự báo65,6423, error−426,3577. Chuỗi được gánSmoothtại origin nhưng vẫn có spike rất lớn, minh họa nhãn không đảm bảo predictable. Không có promotion/event metadata để xác định nguyên nhân, không xóa outlier hoặc SKU này. Worst100errors lưu CSV. Đồ thị Actual vs Forecast cho thấy spike cuối năm bị làm phẳng; residual có đuôi âm lớn, tổngBiasgần0không có nghĩa mọi tuần/SKUkhông lệch.

## Importance, SHAP và biểu đồ

H1CatBoostmask+scale trên256rowsđịnh trước: mean|SHAP|cao nhất rolling_mean_4(0,02942),week_sin(0,02440),rolling_median_4(0,01513),week_cos(0,01329),trend_4_13(0,01207),lag_1(0,00872). Giá trị ở scale normalized, không đơn vị sales gốc; không so độ lớn với bản khôngscale. SHAPadditivity kiểm tra tới1e−6trước clip/rescale, không diễn giải causality. Importance native và raw SHAP/rowkeys đã lưu riêngcho8variantsH1; chưa giải thích H2/H3bằng SHAP.

![Actual và forecast, residual](../results/forecasting/figures/catboost_mask_scale1.png)

![Calibration](../results/forecasting/figures/quantile_calibration.png)

![SHAP](../results/forecasting/figures/shap_catboost_mask_scale1.png)

![Learning curve](../results/forecasting/figures/learning_catboost.png)

Có27PNGtrong figures/:8Actual/residual,8importance,8SHAP,2learning-curvesvà1calibration. Tất cả dựa outputs thật. Learning curves là inner losses theo boostingiteration, không phải performance khi tăng sample size.

## Artifacts, kiểm thử và giới hạn

751.146OOFrows gồm546.288pointvà204.858quantilerows.165joblibbundles gồm132blocksnapshotsvà33finalmodels. validation.json lưu metadatafinalmodels, categoryvocab, cutoff, params,iteration/rowcounts, hashartifacts. metrics_horizon/overall/pattern, residual_summary,worst_cases,studies,curves,importance và SHAPđều được xuất. Không số nào từOfficialTest.

8testmới;fullsuite129pass/0fail/0skip. Có3deprecationwarnings (pandas categorical unknown và LightGBMeval_set), không testfail. ShellPowerShellcó thể báoexit1khi redirection native stderrwarnings dùPythonkhông có exception; đã kiểm tra bằng probe và đối chiếu logFinished, đủartifacts165modelsvàverify_forecasting thành công. Không giấu lỗi training: không cóTraceback, mọi model/OOFđã qua integrity checks. Scripts hiện tương thích versionpinned, cần đổi APIkhi nâng version.

Thí nghiệm là pilot có kiểm soát ngân sách, không chứng minh optimum, generalization ngoài dataset hoặc thắnginventorycost. CatBoostcải thiệnMAEnhẹ ởvalidation, chưađủkhẳngđịnhýnghĩathốngkê; LightGBMchưavượtSBApooledMAE. Các điểm giới hạn compute/cadence/mask/censoring đều giữ trong báo cáo. Không có post-hoc tuning từtest, không thay đổi phase5protocol. Xem MODEL_CARDS.md để bảo vệ thuật toán/công thức. Dừng trướcPhase7.
