# Câu hỏi phản biện và trả lời gợi ý

Ngày 29/11/2026. Có 60 câu; đây là câu trả lời dựa trên code/artifacts, không phải dự đoán hội đồng sẽ hỏi. Khi chưa có bằng chứng, nói rõ chưa thực hiện. Bảng số đầy đủ ở Chương 6, nguồn/hashes ở evidence ledger. Không học thuộc score mà bỏ điều kiện áp dụng.

## Q01. Vì sao chọn đề tài tồn kho thay vì chỉ dự báo?

Dự báo là đầu vào, còn doanh nghiệp cần quyết định khi nào và bao nhiêu hàng. Đồ án kiểm tra accuracy cùng chi phí và fill rate, nên chỉ ra được một mô hình ít lỗi hơn chưa chắc tạo quyết định tốt hơn. Bằng chứng: `reports/thesis/06_THUC_NGHIEM.md`.

## Q02. Đóng góp mới của em là gì?

Em đóng góp hiện thực tích hợp có truy vết, kiểm chứng thời gian/simulator và hệ thống hỗ trợ quyết định trên VN2. Em không sáng tạo Croston/LightGBM/CatBoost hay khẳng định novelty toàn cầu. Bằng chứng: `docs/CONTRIBUTIONS.md`.

## Q03. Dataset có đại diện ngành bán lẻ Việt Nam không?

Không có thông tin để kết luận như vậy. VN2 là dữ liệu nhà bán lẻ ẩn danh; đồ án chỉ đánh giá trong điều kiện dữ liệu và simulator đó. Bằng chứng: README chính thức, `docs/DATA_DICTIONARY.md`.

## Q04. Có bao nhiêu cửa hàng, sản phẩm và chuỗi?

Có {{hist.stores}} cửa hàng,{{hist.products}} sản phẩm và {{hist.pairs}} cặp thực tế. Không tạo mọi tổ hợp store–product; nếu tạo tích Descartes sẽ thêm các chuỗi không tồn tại. Bằng chứng: `reports/data_audit/file_inventory.csv`.

## Q05. Tại sao không nối dọc tất cả file Week 1–8?

Chúng là snapshot tích lũy, lặp lại lịch sử và thêm tuần mới. Nối dọc trực tiếp sẽ nhân bản quan sát; loader lấy đúng tuần/keys và so phần chồng lấn. Bằng chứng: `src/data_loader.py`, `snapshot_consistency.csv`.

## Q06. Số0 có nghĩa là hết hàng không?

Không. Có {{hist.zero_true}} ô zero với In Stock=True trong lịch sử. Zero là không bán được đơn vị nào; nguyên nhân cần thêm thông tin, không tự đổi thành missing/censoring. Bằng chứng: EDA zero–stockout cross-tab.

## Q07. In Stock=False có cho biết bao nhiêu cầu bị mất?

Không. Cờ chỉ mô tả tồn cuối tuần theo nguồn và có thể sai; không biết thời gian stockout hay khách bỏ đi. Vì vậy không gọi imputation là phục hồi chính xác latent demand. Bằng chứng: official README, `docs/STOCKOUT_METHODOLOGY.md`.

## Q08. Doanh số, nhu cầu thật và demand simulator khác nhau thế nào?

Sales là lượng quan sát; latent demand là lượng khách có thể muốn mua nếu đủ hàng, không quan sát trực tiếp. VN2 quy định sales CSV làm demand đầu vào simulator, rồi simulator tính served/lost theo inventory giả lập. Bằng chứng: official rule và `src/inventory_engine.py`.

## Q09. Chất lượng dữ liệu tốt có nghĩa dữ liệu không bị censoring?

Không. Không missing/duplicate/negative chỉ cho biết vượt các kiểm tra dữ liệu, không chứng minh đo được cầu không giới hạn. Đây là khác biệt giữa data validity và validity của suy luận kinh tế. Bằng chứng: `docs/DATA_QUALITY_REPORT.md`.

## Q10. Có xóa outlier không?

Không; không có nhãn lỗi hoặc promotion để xác định đỉnh nào sai. IQR fence toàn historical chỉ để mô tả, không làm bộ lọc fit trên tương lai. Bằng chứng: `src/eda.py`, EDA report.

## Q11. ADI và CV² khác nhau thế nào?

ADI đo khoảng cách trung bình gián tiếp qua T/Npositive; CV² đo biến động lượng bán dương bằng bình phương hệ số biến thiên mẫu. All-zero hoặc thiếu dữ liệu có thể undefined, không tự gán Smooth. Bằng chứng: `src/segmentation.py`.

## Q12. Ngưỡng phân nhóm có tối ưu cho VN2 không?

Không được chứng minh. ADI/CV² tham khảo SBC, còn ABC/XYZ có quy ước công khai; nhóm chỉ giúp mô tả/so lỗi, không tự chọn model bằng nhãn toàn kỳ. Bằng chứng: Chương 3, `docs/SOURCES.md`.

## Q13. Vì sao ABC theo sản lượng?

Không có giá bán hoặc margin nên không thể tính ABC theo giá trị tiền đáng tin cậy. Kết quả không được gọi là nhóm lợi nhuận/doanh thu. Bằng chứng: `docs/DATA_DICTIONARY.md`, segmentation code.

## Q14. Vì sao không random split?

Random split có thể để mô hình nhìn tương lai khi dự báo quá khứ và đánh giá sai khả năng triển khai tuần tự. Dùng expanding historical origins và target-cutoff gate cho toàn pipeline. Bằng chứng: `docs/EXPERIMENT_PROTOCOL.md`.

## Q15. Vì sao117 tuần train và40 tuần validation nhưng chỉ 38 origins?

Để H1–H3 của mọi origin đều có actual nằm trong lịch sử157 tuần. Hai origin cuối không đủ ba tuần đích nên không được dùng để tạo support khác nhau giữa horizon/models. Bằng chứng: `src/backtesting.py`, protocol.

## Q16. Forecast origin và decision week khác nhau ra sao?

Origin t là tuần vừa hoàn tất; decision tuần t+1 dùng thông tin đến t. Với L2, đơn này tới đầu t+3 và liên quan H3. Bằng chứng: `src/targets.py`, official README.

## Q17. Lag1 có phải dữ liệu tuần trước origin?

Trong code đồ án, lag1 là tuần origin đã hoàn tất, targetH1 là tuần kế tiếp. Quy ước này được ghi rõ để tránh shift thêm một tuần hoặc gọi nhầm dữ liệu target là lag. Bằng chứng: `src/features.py` docstring và alignment tests.

## Q18. Kiểm soát leakage của target thế nào?

Training rows chỉ được dùng nếu target_week≤fit_cutoff≤origin; metadata target không vào InputSchema. HPO/early stopping cũng phải dùng các nhãn nằm trong cutoff. Bằng chứng: `src/model_training.py`, `tests/test_target_alignment.py`.

## Q19. File flags chứa test thì làm sao an toàn?

Loader và inference cắt theo as-of-date; chỉ cờ quá khứ được reveal mới dùng. Có scenario frozen Week 0 để không nhận flags mới, không suy chúng từ realized future demand. Bằng chứng: feature leakage tests và EXP08 N manifest.

## Q20. Future perturbation chứng minh được điều gì?

Thay đổi sales/flags sau cutoff rồi xác nhận features, scale và prediction inputs trước cutoff không đổi trong các test cụ thể. Đây là bằng chứng hồi quy tốt, không formal proof mọi input hoặc chống người sửa toàn bộ lịch sử. Bằng chứng: `tests/test_features_leakage.py`.

## Q21. Raw method có loại mọi stockout information không?

Không. Raw giữ sales/target quan sát nhưng vẫn có historical stockout features. Vì vậy raw–mask chỉ cô lập thay đổi effective history/loss trong setup này, không phải ablation “không biết stockout” hoàn toàn. Bằng chứng: `docs/MODEL_CARDS.md`.

## Q22. Masking có bỏ SKU khó khỏi metric không?

Không. Masking tác động nhãn/feature hợp lệ khi fit, còn evaluation giữ toàn {{hist.pairs}} cặp và raw actual. Bỏ SKU khỏi metric để làm đẹp kết quả là một giao thức khác không được làm. Bằng chứng: QA research audit/OOF counts.

## Q23. Historical imputation đã giúp model tốt hơn chưa?

Chưa có thí nghiệm ML/official tương đương raw/mask để kết luận. Code/tests có phương pháp donor quá khứ, nhưng không gán nó thành model đã chứng minh giảm cost. Bằng chứng: `src/stockout_handler.py`, artifact inventory.

## Q24. Vì sao dynamic scaling không fit toàn history một lần?

Vì scale của origin cũ sẽ biết lượng bán tương lai. Đồ án dùng mean trailing53 tuần có cận1 và rescale prediction bằng scale của origin đó. Bằng chứng: `src/forecasting.py`.

## Q25. Global model là gì?

Một estimator theo horizon học từ nhiều chuỗi Store–Product cùng cấu trúc feature. Model có thể dùng quy luật chung và categorical IDs nhưng không bảo đảm mọi chuỗi hưởng lợi; cần metric theo nhóm. Bằng chứng: `src/model_training.py` và model cards.

## Q26. Vì sao direct multi-horizon?

Mỗi h có model riêng, không buộc H2 dùng H1 forecast thay actual. Cách này dễ kiểm tra alignment và phù hợp ba horizons cần cho lead time, nhưng tăng số estimators và không tự mô hình hóa joint distribution. Bằng chứng: training loop.

## Q27. LightGBM khác CatBoost ở đâu trong đồ án?

Cả hai là boosting cây nhưng native categorical/schema và các tham số complexity khác nhau. Đồ án so thư viện với cùng protocol/preprocessing tương ứng; không tuyên bố tự hiện thực thuật toán lõi hoặc đã bật mọi kỹ thuật nêu trong paper. Bằng chứng: `src/models/`, Chương 2.

## Q28. CatBoost tự chống được leakage thời gian không?

Không. Native categorical/ordered methods không thay thế cutoff và temporal holdout. Code còn không đặt Ordered như một biến thể thực nghiệm riêng; không gán mọi tính năng của paper cho run hiện tại. Bằng chứng: model factory và input schema.

## Q29. Tuning có đủ rộng để nói tối ưu không?

Không. Chỉ hai trials mỗi family, budget pilot; có thể tái lập selectedparams nhưng chưa chứng minh convergence hoặc tốt nhất toàn không gian. Bằng chứng: Optuna CSV/config/limitations.

## Q30. Early stopping có nhìn outer validation không?

Không theo protocol/code đã kiểm. Trong train-cutoff, tám target weeks cuối làm inner holdout để chọn iteration, sau đó refit toàn phần hợp lệ trước cutoff. Bằng chứng: `src/model_training.py` và165 bundle audit.

## Q31. ML có thắng baseline không?

Trên pooledhistorical MAE, CatBoost mask+scale {{catboost_mask_scale1.MAE}} thấp hơn SBA {{sba.MAE}}. Tuy nhiên không thắng mọi metric và Official cost không tốt nhất; cần nêu cả hai phạm vi. Bằng chứng: bảng6.1 và 6.5 của luận văn.

## Q32. ETS trong code có phải full automatic ETS không?

Không. `ets_ann` là level smoothing với alpha cố định, không likelihoodfit/tự chọn trendseasonality. Em mô tả đúng baseline đã chạy để tránh nhận công của quy trình chưa triển khai. Bằng chứng: `src/baselines.py`.

## Q33. Croston xử lý zero thế nào?

Chỉ update size/interval khi có lượng dương, giữ mức forecast giữa các event. Chuỗi toàn zero trả0; zero kéo dài sau một event không tự làm forecast về0, nên có nguy cơ với obsolescence. Bằng chứng: baseline code/tests.

## Q34. WAPE hoặc MASE mẫu số0 xử lý thế nào?

Trả undefined/NaN và lưu validcount, không trả0 để giả là perfectaccuracy. MASE chỉ tổng hợp những hàng có training-scale hợp lệ. Bằng chứng: `src/metrics.py`, denominator tests.

## Q35. Quantile0,9 có bảo đảm fill rate90% không?

Không. Quantile là ngưỡng phân phối demand từng horizon, fill rate phụ thuộc tồn/pipeline/rule và nhiều tuần. Calibration trên observed sales cũng chưa bảo đảm; không đánh đồng hai đại lượng. Bằng chứng: quantile calibration và simulation results.

## Q36. Quantile crossing được xử lý ra sao?

Lưu prediction_raw, sắp các quantile tăng tại từng SKU/origin/horizon và báo trước/sau. Việc sắp giải quyết thứ tự, không tự khắc phục misspecification/calibration. Bằng chứng: quantile_model và CSV calibration.

## Q37. Newsvendor cho quantile tối ưu của VN2 luôn đúng không?

Không. Critical ratio là kết quả một kỳ với giả định chi phí/phân phối thích hợp. VN2 có lead time, pipeline, lost sales và horizon nhiều tuần, nên ratio chỉ là tham chiếu lý thuyết. Bằng chứng: công thức 2.4 và mục newsvendor của luận văn.

## Q38. Đơn đầu tuần 1 nhận tuần nào?

Đầu tuần 3 với L2. Origin là cuối Week 0 nên targetH3 thuộc Week 3; nhầm origin với decisionweek dễ lệch một tuần. Bằng chứng: officialREADME, lead_time tests.

## Q39. Công thức bảo toàn tồn kho là gì?

Tồn cuối= tồn cuối trước+receipts−served; served=min(available, demand), lost=demand−served. Không trừ demand toàn phần để làm tồn âm. Bằng chứng: `src/inventory_engine.py`, hand-calculation tests.

## Q40. Lost sales có chuyển thành backorder không?

Không. Lượng mất được tính cost trong tuần, không tạo nợ đơn vị phải phục vụ tuần sau. Sentinel test nhiều tuần kiểm lại việc hàng về chỉ phục vụ demand tuần hiện tại. Bằng chứng: `test_lost_sales_are_not_backorders`.

## Q41. Inventory position khác on-hand thế nào?

Position gồm on-hand cộng pipeline chưa nhận, còn on-hand chỉ lượng hiện có. Khi project, phải xét tuần đến cụ thể và sales bị mất trong lead time, không coi mọi pipeline đều bán được ngay. Bằng chứng: inventory_state/project_inventory.

## Q42. Safety buffer có phải độ lệch chuẩn đã fit không?

Không. Code dùng half-width(q 90−q 10)/2 làm heuristic, không Gaussianσ. Selectedsafetyfactor bằng 0 khiến EXP07 trùng EXP06; em không sửa k để tạo kết quả khác. Bằng chứng: `src/policies/`, selected policy artifact.

## Q43. Tại sao score chỉ Week 3–8?

Đơn mới chưa đến ở Week 1–2 nên mọi policy chịu cùng setup {{EXP01.setup}} EUR. Officialscore Week 3–8 mới phản ánh những quyết định có thể tác động theoL2. Bằng chứng: officialsource và weekly costs.

## Q44. Có parity nghĩa simulator chắc chắn đúng mọi scenario không?

Không. Same-orders parity kiểm đúng canonical VN2 với bộ đơn đã lưu, còn arbitraryL/cost/review phải có tests riêng. Code có manual oracles L0/1/2/3 nhưng không suy thành formal proof mọi quy tắc mở rộng. Bằng chứng: official parity và lead time tests.

## Q45. Policy có tối ưu toàn cục không?

Không. Chọn minimum cost trong grid hữu hạn và tham số khóa từ tuning historical. Không biết có policy hoặc chuỗi đơn ngoài grid tốt hơn hay không. Bằng chứng:22 candidate grid/protocol.

## Q46. Kết quả chi phí tốt nhất thực tế là gì?

Trong16 experiments đã khóa, Croston+order-up-to {{EXP03.score}} EUR, giảm {{EXP03.cost_reduction}}% so benchmark {{EXP01.score}} EUR. Đây là thứ hạng trong tập đó, không thắng mọi thuật toán hoặc được chọn lại làm policy test mới. Bằng chứng: officialcomparison CSV.

## Q47. Có giảm cost mà gây hại service không?

Có. Croston fill {{EXP03.fill_rate}}% so benchmark {{EXP01.fill_rate}}%, giảm {{delta.fill}} điểm phần trăm. Theo đơn giá VN2, giảm holding bù shortage; doanh nghiệp có minimum service khác sẽ cần bài toán chọn mới. Bằng chứng: comparison/holding–shortage breakdown.

## Q48. Tại sao raw/mask/scaling không cải thiện đồng nhất?

Masking bỏ nhãn có thể làm giảm thông tin; scaling đổi mức ảnh hưởng giữa các chuỗi; nhu cầu spike/zero và pilot HPO cũng ảnh hưởng. Đây là các giải thích phù hợp, chưa chứng minh nguyên nhân duy nhất. Bằng chứng: ablation CSV và training metadata.

## Q49. EXP08 có phải stockout-aware quantile model mới?

Không. Đó là hybrid masked point projection kết hợp raw LightGBM quantile đã train; không gán nó thành một loss/model mới. Bằng chứng: frozen config và FrozenForecaster routing.

## Q50. Có chạy Monte Carlo chưa?

Chưa. Không có code scenario/convergence/model joint distribution đã kiểm, nên không đưa EXP09 hoặc bảng lợi ích giả. Đây là hướng phát triển cần protocol riêng. Bằng chứng: artifact inventory và Phase 7/8 reports.

## Q51. Sensitivity chi phí có phải tối ưu lại theo chi phí mới?

Không. Cost grid tái tính trên path/quyết định đã khóa; lead time what-if chạy historical MA26 với warm-up phù hợp. Không coi các ô heatmap là official score mới hay policy đã tune cho cost mới. Bằng chứng: sensitivity scope columns.

## Q52. Tại sao không lấy mỗi dòng OOF để bootstrap độc lập?

Targets/horizons lặp và các quan sát cùng chuỗi phụ thuộc thời gian. Nếu bootstrap cần thiết kế block/cấp chuỗi phù hợp; hiện không có confidence interval đã chạy để khẳng định significance. Bằng chứng: protocol và KNOWN_LIMITATIONS.

## Q53. Official Test có thật sự chưa từng nhìn thấy không?

Không thể nói vậy. Benchmark/parity đã tiếp xúc test, có aborted run kỹ thuật trước accepted run. Em công khai các mốc và không tune parameters từ test trong Phase 11/12. Bằng chứng: DATA_LEAKAGE_AUDIT và technical_correction_audit.

## Q54. Lỗi technical rerun là gì và có che giấu không?

Nhánh quantile scenario thiếu flags chưa che flags mới đúng, run bị dừng, sửa route/cache và thêm regression trước manifest mới. Giữ run cũ, không đổi weights/hyperparameters; không trình bày kết quả như test hoàn toàn chưa quan sát. Bằng chứng: Chương 6 và correction audit JSON.

## Q55. Làm sao chứng minh tái lập?

Phase 11 dùng venv Windows mới, chạy data/baseline/train/evaluate trong sandbox; {{repro.baselines.rows}} baseline và {{repro.forecasting.rows}} ML predictions có max diff 0 và selected params khớp. Cần supplied asset bundle, không claim bare clone/crossplatform. Bằng chứng: isolated_reproduction.json.

## Q56. Có bao nhiêu tests thực chạy và lỗi còn lại?

Phase 11 có {{qa.tests}} passed,0 fail/skip, còn 3 warnings. Các giới hạn frozen knobs, missing ADI v1 và CatBoost all-constant vẫn được ghi; full test pass không có nghĩa không còn lỗi. Bằng chứng: TEST_REPORT/KNOWN_LIMITATIONS.

## Q57. Database khớp source bằng cách nào?

Đối soát keys/values và nguồn, không chỉ counts; FK/integrity, forecasts, orders, pipeline và {{db.ExperimentMetrics}} metrics được kiểm. Import boundary mới kiểm journal đủ orders và phát hiện count-preserving tamper. Bằng chứng: QA database.json và validated_import.

## Q58. Dashboard có train khi đổi bộ lọc hoặc show random metrics không?

Không. UI đọc DB/artifacts và cached inference/services; What-if dùng historical MA26 riêng. Missing model/results và empty scope hiện thông báo, không tạo dữ liệu thay thế. Bằng chứng: dashboard services/AppTest/smoke.

## Q59. SHAP trên trang là giải thích final model từng SKU à?

Không. Artifact hiện là global mean absolute SHAP trên rolling OOF H1 sample; UI ghi fit/sample/version. Đơn hàng có trace số học as-of riêng; SHAP không chứng minh causal và không được đồng nhất với order reason. Bằng chứng: explanation_provenance và test QA.

## Q60. Đồ án đã sẵn sàng production/nộp bảo vệ chưa?

Em có bản thảo và bằng chứng nghiên cứu trong phạm vi đã kiểm, nhưng chưa có template/rubric trường, duyệt GVHD, diễn tập thời gian hay chứng nhận production security/load. Việc cần làm là chốt yêu cầu nộp, giữ nguồn và luyện demo/limitations trung thực. Bằng chứng: FINAL_CHECKLIST.
