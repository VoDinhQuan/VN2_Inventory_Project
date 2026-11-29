# Tài liệu tham khảo

**APA 7 tạm thời**, do chưa có quy định trích dẫn của trường. Ngày xác minh29/11/2026. Nguồn phương pháp không phải nguồn số liệu thực nghiệm của đồ án. Không đưa tài liệu chưa xác minh vào danh mục để tăng số lượng. DOI của bài tạp chí được kiểm tra qua Crossref; trường metadata không nhất quán được đối chiếu với bản gốc. Nguồn nội bộ được dẫn bằng đường dẫn artifact và SHA-256 trong evidence ledger.

<a id="catdocs"></a>
CatBoost. (n.d.). *How training is performed*. Retrieved November 29, 2026, from https://catboost.ai/docs/en/concepts/algorithm-main-stages

<a id="croston1972"></a>
Croston, J. D. (1972). Forecasting and stock control for intermittent demands. *Operational Research Quarterly, 23*(3), 289–303. https://doi.org/10.1057/jors.1972.50

<a id="hyndman2021"></a>
Hyndman, R. J., & Athanasopoulos, G. (2021). *Forecasting: Principles and practice* (3rd ed.). OTexts. https://otexts.com/fpp3/

<a id="ke2017"></a>
Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q., & Liu, T.-Y. (2017). LightGBM: A highly efficient gradient boosting decision tree. *Advances in Neural Information Processing Systems, 30*. https://proceedings.neurips.cc/paper/2017/hash/6449f44a102fde848669bdd9eb6b76fa-Abstract.html

<a id="koenker1978"></a>
Koenker, R., & Bassett, G., Jr. (1978). Regression quantiles. *Econometrica, 46*(1), 33–50. https://doi.org/10.2307/1913643

<a id="lgbmdocs"></a>
LightGBM. (n.d.). *Parameters*. Retrieved November 29, 2026, from https://lightgbm.readthedocs.io/en/stable/Parameters.html

<a id="mit2014"></a>
MIT OpenCourseWare. (2014). *Newsvendor inventory problem* [Lecture notes, 15.772J D-Lab: Supply Chains]. https://ocw.mit.edu/courses/15-772j-d-lab-supply-chains-fall-2014/resources/mit15_772jf14_newsboy/

<a id="optunadocs"></a>
Optuna. (n.d.). *optuna.samplers.TPESampler*. Retrieved November 29, 2026, from https://optuna.readthedocs.io/en/stable/reference/samplers/generated/optuna.samplers.TPESampler.html

<a id="prok2018"></a>
Prokhorenkova, L., Gusev, G., Vorobev, A., Dorogush, A. V., & Gulin, A. (2018). CatBoost: Unbiased boosting with categorical features. *Advances in Neural Information Processing Systems, 31*. https://proceedings.neurips.cc/paper/2018/hash/14491b756b3a51daac41c24863285549-Abstract.html

<a id="supchainsnd"></a>
SupChains. (n.d.). *VN2 inventory competition*. Retrieved November 29, 2026, from https://supchains.com/vn2-inventory-competition/

<a id="sba2005"></a>
Syntetos, A. A., & Boylan, J. E. (2005). The accuracy of intermittent demand estimates. *International Journal of Forecasting, 21*(2), 303–314. https://doi.org/10.1016/j.ijforecast.2004.10.001

<a id="sbc2005"></a>
Syntetos, A. A., Boylan, J. E., & Croston, J. D. (2005). On the categorization of demand patterns. *Journal of the Operational Research Society, 56*(5), 495–503. https://doi.org/10.1057/palgrave.jors.2601841

<a id="szablowski2026"></a>
Szabłowski, B. (2026). *One global model, many behaviors: Stockout-aware feature engineering and dynamic scaling for multi-horizon retail demand forecasting with a cost-aware ordering policy (VN2 winner report)* [Preprint]. arXiv. https://doi.org/10.48550/arXiv.2601.18919

## Mức kiểm chứng và cách dùng

Tên tác giả/title/năm của LightGBM/CatBoost đối chiếu proceedings gốc. Croston/SBC/SBA/quantile có metadata Crossref tại `source_verification/crossref_metadata.json`; bài quantile Crossref chỉ ghi trang bắt đầu33, dải33–50 được đối chiếu PDF bài gốc từ Berkeley và bản ghi BLS. Croston dùng tên tạp chí lịch sử *Operational Research Quarterly*, khác tên series hiện nay trên publisher. Không dùng năm publisher upload2017 thay năm xuất bản1972/2005.

Một số full text publisher bị403; không tuyên bố đã truy cập toàn văn qua paywall. Nội dung triển khai công thức được đối chiếu source dự án, textbook và những phần tài liệu thực truy cập; bibliography không thay bằng chứng chạy code. Trang FPP3 cập nhật liên tục; dùng năm ấn bản2021 và ghi ngày truy cập trong hồ sơ nguồn. MIT ghi giảng viên Stephen Graves; PDF lecture notes đã mở để đối chiếu công thức newsvendor. Winner report là tham khảo thiết kế, không phải thuật toán được tái lập nguyên vẹn hoặc nguồn kết quả đồ án.
