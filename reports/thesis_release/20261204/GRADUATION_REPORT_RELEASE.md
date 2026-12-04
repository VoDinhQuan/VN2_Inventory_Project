# ỨNG DỤNG HỌC MÁY TRONG DỰ BÁO NHU CẦU VÀ TỐI ƯU HÓA CHÍNH SÁCH HÀNG TỒN KHO NGÀNH BÁN LẺ: NGHIÊN CỨU THỰC NGHIỆM TRÊN BỘ DỮ LIỆU VN2

> Phiên bản báo cáo riêng ngày 05/12/2026: kế thừa bản thảo gọn, cập nhật QA/UI và phụ lục release; bản nghiên cứu gốc giữ nguyên. APA7 vẫn tạm thời; chưa có mẫu trường hoặc duyệt GVHD. Bảng kết quả mới và phạm vi metric xem [EXPERIMENT_SUMMARY.md](EXPERIMENT_SUMMARY.md).


**Bản thảo rút gọn cho đồ án đại học — 03/12/2026.** Đây là bản nội dung có thể biên tập, chưa phải bản nộp theo mẫu trường. Trường/khoa, họ tên/mã sinh viên, giảng viên, mẫu bìa, quy định trình bày và ngày bảo vệ: **chưa cung cấp**. APA 7 tạm thời. Không tạo chữ ký, hồ sơ hành chính hoặc xác nhận duyệt thay người có thẩm quyền.

Bản nghiên cứu đầy đủ và evidence bindings cũ được giữ nguyên tại [THESIS_FULL.md](../../thesis/THESIS_FULL.md). Bản này chỉ thu gọn trọng tâm và cách giải thích, không thay feature, trọng số hoặc kết quả đã khóa. Các giá trị chèn trong văn bản/bảng được kết nối tới nguồn/SHA bằng `reports/graduation_final/evidence/20261203_final/render_02/bindings.json`.

## Tóm tắt

Đồ án xây dựng VN2 Intelligence, hệ thống hỗ trợ quyết định tồn kho bán lẻ bằng Python, SQLite và Streamlit. Dữ liệu có 67 cửa hàng, 297 sản phẩm, 599 cặp thực và 157 tuần lịch sử. Pipeline nối dự báo lượng bán H1–H3 với chính sách đặt hàng và mô phỏng lost sales. Hai họ học máy LightGBM/CatBoost được đặt cạnh Official Benchmark, Moving Average 26 và Croston; các phương pháp nâng cao vẫn giữ trong phụ lục/hệ thống gốc.

Trong Official Test đã khóa, Croston + Order-up-to có chi phí 4.012,4 EUR, LightGBM Mask + Scaling có 4.065,0 EUR, so với Benchmark 4.334,0 EUR. Tuy nhiên mức phục vụ tương ứng là 80,2872%, 78,2712% và 89,7490%. Kết quả không chứng minh giảm chi phí đồng nghĩa nâng mọi chỉ tiêu. Việc hoàn thiện hiện tại sử dụng artifacts sẵn có, kiểm tra lại pipeline và tài liệu, không huấn luyện hoặc chọn lại mô hình bằng test.

**Từ khóa:** dự báo lượng bán; học máy; nhu cầu gián đoạn; Order-up-to; mô phỏng mất bán hàng; hệ thống hỗ trợ quyết định.

## Thuật ngữ dùng trong báo cáo

| Thuật ngữ | Cách hiểu trong đồ án |
|---|---|
| Store–Product / SKU | Cặp cửa hàng–sản phẩm, đơn vị chuỗi dự báo |
| Observed sales | Lượng bán quan sát, không phải doanh thu tiền hoặc nhu cầu tiềm ẩn |
| Stockout / censored sales | Hết hàng / lượng bán có thể bị giới hạn bởi cung ứng |
| Forecast origin / horizon | Tuần cuối đã biết / khoảng cách một, hai hoặc ba tuần đến target |
| OOF / rolling validation | Dự báo ngoài dữ liệu fit tại từng origin / kiểm định tiến theo thời gian |
| Mask / scaling | Che quan sát nghi bị giới hạn cung ứng / chuẩn hóa mức theo lịch sử đã biết |
| On-hand / pipeline / inventory position | Hàng đã có / hàng đang về / tổng hai phần tại thời điểm quyết định |
| Lost sales / Fill Rate | Nhu cầu không được phục vụ trong tuần / tỷ lệ tổng served trên tổng demand mô phỏng |
| Artifact / manifest | File đầu ra lưu được / danh mục nguồn, cấu hình và checksum |

# Chương 1. Tổng quan đề tài

## 1.1. Bối cảnh và vấn đề

Quản lý tồn kho cần cân bằng hai tình huống: giữ nhiều hàng làm phát sinh chi phí lưu kho, giữ ít hàng có thể làm mất bán hàng. Một dự báo có sai số thấp chưa tự xác định được lượng đặt, vì quyết định còn phụ thuộc tồn hiện tại, hàng đang về, lead time và hàm chi phí. Vì vậy đề tài nghiên cứu cả dự báo và bước chuyển dự báo thành quyết định.

VN2 cung cấp một bài toán có dữ liệu lịch sử, quy tắc nhận hàng và simulator chính thức. Trang ban tổ chức mô tả dữ liệu bán lẻ ẩn danh và bài toán sáu lần đặt hàng; kết quả riêng của đồ án được tính từ files local, không dùng thành tích người tham gia khác làm số liệu của mình. Xem [SupChains](https://supchains.com/vn2-inventory-competition/) và hồ sơ Data Audit của dự án.

Vấn đề nghiên cứu được giới hạn ở dữ liệu theo tuần và mô phỏng có lead time xác định. Đề tài không xây ERP hoặc dự báo đầy đủ mọi tác động giá, khuyến mãi, thời tiết và hành vi khách hàng vì dữ liệu không cung cấp các yếu tố đó.

## 1.2. Mục tiêu và câu hỏi nghiên cứu

Mục tiêu là tổ chức pipeline tin cậy, đánh giá hai họ ML cạnh các đối chứng dễ hiểu, chuyển H1–H3 thành lượng đặt và xây website để người dùng truy xuất, so sánh, giải thích kết quả. Tiêu chí thành công bao gồm tính đúng và khả năng trình bày; không đặt điều kiện ML bắt buộc thắng mọi baseline.

| Câu hỏi | Cách kiểm chứng | Vị trí kết luận |
|---|---|---|
| RQ1: Hai họ ML dự báo tốt hơn các đối chứng trong phạm vi nào? | Historical OOF và bảng Official pooled, cùng tập hàng theo từng scope | Chương 5.1–5.2, Chương 7 |
| RQ2: Khi ghép với Order-up-to, chi phí và phục vụ đánh đổi ra sao? | Cùng demand path, trạng thái ban đầu, score Week 3–8; xem holding/shortage/fill | Chương 5.3–5.4 |
| RQ3: Pipeline có được kiểm chứng và đưa vào DSS giải thích được không? | Tests, nguồn/checksum, inference bằng bundles cũ, SQL, CSV và sáu trang thật | Chương 4, Chương 6 |

## 1.3. Đối tượng, phạm vi và phương pháp

Đối tượng là các chuỗi Store–Product thực tế. Trọng tâm gồm EXP01 Official Benchmark, EXP02 MA26, EXP03 Croston, EXP06S LightGBM Mask + Scaling và EXP05S CatBoost Raw + Scaling. Đây là nhóm đại diện do phạm vi trình bày yêu cầu, không phải một lần lựa chọn lại mô hình hoặc tham số từ kết quả test.

Phương pháp gồm kiểm định dữ liệu, phân tích mô tả, tạo feature as-of, validation theo thời gian, so sánh sai số và chi phí, cùng kiểm thử phần mềm. Thực nghiệm đã chạy được bảo toàn. Trong lượt hoàn thiện, chỉ tái đối chiếu các đầu ra, trọng số và đơn cũ; không tạo một test độc lập mới để cải thiện kết luận.

## 1.4. Ý nghĩa và bố cục

Đóng góp ứng dụng là một chuỗi xử lý có truy vết và giao diện giải thích quyết định. Đóng góp kỹ thuật là gắn forecast với simulator được kiểm parity, bảo toàn pipeline đang vận chuyển và xuất đơn đúng template. Đây là ứng dụng/tái lập có kiểm chứng, không phát minh LightGBM, CatBoost hay chứng minh một chính sách tối ưu toàn cục.

Báo cáo đi từ lý thuyết đến dữ liệu/phương pháp, thiết kế phần mềm, kết quả, kiểm thử rồi kết luận. Các thuật toán và ablations ngoài năm cấu hình được chuyển sang tài liệu gốc/phụ lục để người đọc vẫn kiểm tra được kết quả bất lợi.

# Chương 2. Cơ sở lý thuyết

## 2.1. Dự báo lượng bán theo thời gian

Dự báo ước lượng giá trị chưa biết từ thông tin đã có. Với chuỗi tuần, origin o là tuần cuối đã biết; ŷ(o+h|o) là dự báo target o+h. Dự báo H1, H2 và H3 trong đồ án đều được tạo từ cùng origin. Nội dung tổng quan về workflow và validation được tham khảo từ [Hyndman và Athanasopoulos](https://otexts.com/fpp3/); cách triển khai cụ thể phải đối chiếu source của dự án.

Nhu cầu gián đoạn có nhiều tuần không phát sinh bán hàng và các lần bán dương cách nhau. Sales bằng 0 không tự xác định lý do: có thể không có cầu hoặc bị hạn chế cung ứng. Khi true latent demand không quan sát được, sai số dự báo trên sales chỉ đánh giá một mục tiêu quan sát, không đo chính xác sai số đối với nhu cầu bị mất.

## 2.2. Moving Average và Croston

MA26 dự báo bằng trung bình 26 tuần cuối đã biết. Trong implementation, cùng mức được lặp cho ba horizon. Đây là đối chứng ít tham số, có thể ổn định nhưng phản ứng chậm trước thay đổi mức. Không gọi MA26 là Official Benchmark.

Croston theo dõi riêng kích thước lần bán dương z và khoảng cách giữa các sự kiện p. Khi có lần dương mới, cập nhật làm trơn z và p với alpha 0,1, sau đó dùng z/p làm mức dự báo. Khởi tạo và trường hợp toàn zero được xác định trong `src/baselines.py`; không suy rằng tên Croston đủ đảm bảo mọi implementation giống nhau. Tài liệu gốc: Croston (1972), metadata/DOI trong bibliography; công thức cài đặt được kiểm bằng tests.

Official Benchmark có xử lý mùa vụ và policy riêng từ source ban tổ chức. Nó là mốc đối chiếu bài toán, không được thay bằng Order-up-to ba tuần hoặc sửa để khớp số công bố.

## 2.3. LightGBM và CatBoost

Hai họ ML đều thuộc nhóm cây tăng cường gradient: mô hình cộng nhiều cây để giảm lỗi dự đoán. LightGBM là implementation được giới thiệu bởi [Ke và cộng sự (2017)](https://proceedings.neurips.cc/paper/2017/hash/6449f44a102fde848669bdd9eb6b76fa-Abstract.html). CatBoost tập trung vào xử lý categorical và các vấn đề prediction shift trong thiết kế thuật toán, theo [Prokhorenkova và cộng sự (2018)](https://proceedings.neurips.cc/paper/2018/hash/14491b756b3a51daac41c24863285549-Abstract.html). Không lấy kết quả benchmark trong hai bài báo làm kết quả VN2 của đồ án.

Implementation local sử dụng regressors của thư viện, không tự viết thuật toán cây. Hai family phù hợp bảng feature và mã danh mục đã có. Học global nghĩa là nhiều chuỗi cùng góp hàng training. Direct multi-horizon nghĩa là ba estimator, mỗi estimator nhắm một horizon; không dự báo đệ quy bằng actual tương lai.

LightGBM dùng categorical vocabulary fit trên train; CatBoost dùng chuỗi và danh sách `cat_features`. Numeric missing được giữ theo khả năng thư viện. Không khẳng định mọi kỹ thuật trong bài báo đều được bật, hoặc constructor hiện tại chắc chắn chọn Ordered boosting khi source không đặt tùy chọn đó.

## 2.4. Các chỉ số dự báo

Đặt eᵢ = ŷᵢ − yᵢ, n là số forecast được đánh giá trong một scope:

```text
MAE  = Σ|eᵢ| / n
RMSE = sqrt(Σeᵢ² / n)
WAPE = Σ|eᵢ| / Σ|yᵢ|
Bias = Σeᵢ / n
```

MAE/RMSE/Bias có đơn vị hàng; WAPE là tỷ lệ và chỉ xác định khi mẫu số khác 0. RMSE phạt lỗi lớn mạnh hơn MAE. Bias dương biểu thị thiên cao, âm thiên thấp. Mỗi phép so sánh cần cùng hàng hỗ trợ; không lấy pooled MAE và MAE lọc score window làm hai giá trị của cùng một metric scope.

## 2.5. Tồn kho và hàm mục tiêu

Tồn đã có là on-hand I, hàng đang về là pipeline P, inventory position IP = I + P. Với coverage ba tuần, target S là tổng H1–H3 và đơn Q = ceil(max(S − IP, 0)). Đây là quy tắc Order-up-to đang dùng cho bốn cấu hình không phải Benchmark trong nhóm chính.

Simulator phục vụ min(tồn đầu sau nhận hàng, demand). Phần không phục vụ là lost sales, không backorder. Chi phí tuần C = 0,2 × tồn cuối + 1 × lost sales, đơn vị EUR theo VN2. Fill Rate = Σserved/Σdemand. Average Inventory trong bảng là trung bình tồn cuối trên tất cả cặp–tuần của score scope. Bản chất hàm mục tiêu khiến chi phí và phục vụ cần phân tích riêng.

# Chương 3. Dữ liệu và phương pháp thực hiện

## 3.1. Nguồn và cấu trúc

Dữ liệu lịch sử gồm 94.043 quan sát trên 599 cặp thực, không lấy tích số cửa hàng và sản phẩm. Long format có một hàng theo cặp–tuần; schema và thứ tự template gốc được giữ. Các snapshot Sales Week 1–8 là dữ liệu được reveal theo thời gian, không phải tám tập huấn luyện độc lập.

| Nhóm file | Ý nghĩa nghiệp vụ | Vai trò trong pipeline |
|---|---|---|
| Week 0 Sales | Lượng bán lịch sử đến 08/04/2024 | Nguồn historical, chuyển wide sang long |
| In Stock | Cờ còn hàng theo cặp–tuần | Chỉ dùng cờ đã có tại as-of; False không đo lượng cầu mất |
| Master | Phân cấp sản phẩm/cửa hàng | Categorical/hierarchy; snapshot thiếu effective dates |
| Initial State | Tồn và hàng đang vận chuyển tại Week 0 | Khởi tạo simulator; khác lịch sử tồn kho thật |
| Submission Template | Cặp và thứ tự bắt buộc | Kiểm đơn/CSV đầy đủ |
| Sales Week 1–8 | Dữ liệu mở dần của giai đoạn chính thức | Reveal sau khi đã ghi quyết định, hậu kiểm kết quả |

Nguồn schema chi tiết: `docs/DATA_DICTIONARY.md`, `docs/DATA_QUALITY_REPORT.md` và raw files trong `reference/`. Không nhận diện nhà bán lẻ hoặc bổ sung giá bán khi dataset không có.

## 3.2. Khám phá và chất lượng

Tổng lượng bán lịch sử là 276.648 đơn vị. Có 40.614 quan sát bằng 0, chiếm 43,1866%; cờ False có 10.517 quan sát, chiếm 11,1832%. Có 30.097 quan sát zero nhưng cờ True, cho thấy không thể đồng nhất mọi zero với stockout. Số missing cells trong audit gốc là 0; điều này không làm mất nhu cầu kiểm soát missing khi sang nguồn khác hoặc khi flag chưa được reveal.

EDA cho thấy cần thử cả đối chứng cho chuỗi gián đoạn lẫn mô hình global. Các biểu đồ mô tả toàn lịch sử không được dùng như phân nhóm đã fit sẵn cho các fold trước. Outlier được giữ; không xóa chỉ vì làm metric xấu hơn. Số liệu EDA ở đây mô tả observed sales, không phải lượng cầu tiềm ẩn.

## 3.3. Tiền xử lý và nhóm feature

Raw sales giữ nguyên. Masking biến effective sales tại cờ False đã biết thành NA và không dùng nhãn đó để fit; không biến mọi zero thành missing. CatBoost Raw + Scaling vẫn giữ các feature cờ đã biết, nhưng nhãn/effective series dùng raw. Không gọi masking là khôi phục lượng cầu mất.

Feature được trình bày theo tám nhóm: lag; rolling 4/13/26; trend ngắn so dài; calendar; stockout/missing flags; scaling theo tối đa 53 tuần; categorical/hierarchy; tần suất gián đoạn. Trong API, lag_1 là giá trị ở origin, không phải dữ liệu của target. Các cột raw/derived và target được phân biệt; nhãn không đi vào `InputSchema.columns`.

Scaling là quy tắc theo từng origin và chuỗi. Các mức/rolling liên quan được chia cho scale; target training dùng cùng scale, kết quả suy luận nhân lại về đơn vị hàng. Quy tắc clip scale tối thiểu 1 và xử lý thiếu theo source được giữ, không thay bằng scaler fit trên toàn dữ liệu.

## 3.4. Validation và huấn luyện

Thiết kế initial train 117 tuần, rolling validation 40 tuần và Official Test tám tuần được giữ. Dùng 38 origins chung để ba horizon đều có target trong lịch sử. ML refit mỗi 12 origins, baseline cập nhật mỗi tuần; đây là khác biệt tài nguyên đã công khai, không mô tả hai cadence là một.

Optuna dùng hai trials cho mỗi family, seed 2026 và hai origins nằm trong initial train. Early stopping lấy tám target-weeks cuối trong train cutoff, chọn số cây rồi refit trên toàn dữ liệu hợp lệ đến cutoff. Final weights fit trên toàn 157 tuần lịch sử sau khi params đã khóa. Một số knobs của runner V1 được cố định trong code; nhiệm vụ này không đổi YAML để tạo ra một phương pháp khác.

Point LightGBM fit theo L2 regression, CatBoost fit theo RMSE; study lựa chọn params bằng MAE trung bình, còn chi phí tồn kho được đánh giá sau khi áp dụng policy. Không đồng nhất ba mục tiêu này hoặc gọi đây là huấn luyện trực tiếp theo cost.

LightGBM được lưu với num_leaves = 15, learning_rate = 0,09983035. CatBoost được lưu với depth = 5, learning_rate = 0,09983035. Đây là params đã có trong artifacts, không kết quả tuning mới; số cây thay đổi theo horizon/fold do early stopping.

## 3.5. Chống leakage

Mọi feature tại origin chỉ dùng thông tin đến origin. Training row cần target_week ≤ training cutoff; kiểm origin không đủ. Categorical vocabulary fit trên training; imputation/scale dùng quá khứ. Calendar của target có thể biết trước, còn actual và stock flag tương lai không thể dùng trước reveal.

Pipeline có test future perturbation: thay đổi dữ liệu sau cutoff và kiểm feature/prediction input trước cutoff không đổi. Khi không được cấp stockout flag mới, flag được coi là chưa biết theo as-of; không suy từ zero. EXP08N là nhánh nghiên cứu nâng cao về frozen flags, không làm đại diện chính.

## 3.6. Đơn hàng và tuần mô phỏng

Với bốn cấu hình Order-up-to chính, H1–H3 tạo S; IP lấy I cộng toàn bộ pipeline. Quyết định đầu Week k dùng origin cuối k−1; lead time 2 nên đơn nhận đầu k+2, tương ứng H3 theo origin. Week 1–6 đặt, Week 7–8 không đặt mới. Week 1–2 mô phỏng nhưng không chấm điểm; score là Week 3–8.

Các bước mỗi tuần là ghi đơn trước reveal, nhận hàng đến hạn, phục vụ demand, ghi lost sales, tính tồn cuối và chi phí. Mô hình không được biết demand tuần hiện tại trước quyết định. Trong kiểm toán, chỉ tái chấm chính các đơn cũ; không tạo phương án mới để xem phương án nào tốt hơn trên test.

# Chương 4. Phân tích, thiết kế và xây dựng hệ thống

## 4.1. Yêu cầu và tác nhân

Người dùng chính là người phân tích/sinh viên trình bày đồ án; giảng viên có thể quan sát và kiểm kết quả. Hệ thống local không triển khai đăng nhập/phân quyền. Sáu yêu cầu chức năng là tổng quan, phân tích dữ liệu, dự báo, so sánh mô hình, quản lý tồn kho mô phỏng và giải thích đề xuất đặt hàng. Xuất CSV phải đủ cặp/thứ tự VN2 dù bảng được lọc.

Yêu cầu chất lượng gồm truy xuất nguồn, thống nhất phạm vi metric, không huấn luyện khi đổi filter, xử lý empty/error state và kiểm thử trên máy hiện có. Không tuyên bố SLA sản xuất, đồng bộ thời gian thực hoặc khả năng nhiều người dùng khi chưa triển khai/kiểm chứng.

**Hình 4.1. Use cases của luồng chính. Nguồn: source sáu trang hiện tại.**

```mermaid
flowchart LR
    U[Người phân tích] --> A([Xem tổng quan])
    U --> B([Khám phá dữ liệu])
    U --> C([Xem forecast H1-H3])
    U --> D([So sánh cấu hình])
    U --> E([Xem snapshot tồn kho])
    U --> F([Giải thích đơn đã lưu])
    F --> G([Xuất CSV đủ template])
```

## 4.2. Kiến trúc và dòng dữ liệu

**Hình 4.2. DFD giản lược/kiến trúc pipeline. Nguồn: các module hiện có.**

```mermaid
flowchart LR
    R[(CSV VN2)] --> P1[Loader / audit]
    P1 --> H[(Historical long)]
    H --> P2[Features và training offline]
    P2 --> M[(Model / forecast artifacts)]
    M --> P3[Policy và simulator offline]
    P3 --> X[(Results và manifest)]
    X --> P4[Import đã kiểm chứng]
    P4 --> D[(SQLite)]
    D --> S[Services chỉ đọc / cache]
    S --> UI[Sáu trang Streamlit]
    UI --> O[CSV cho người xem]
```

Mô hình và simulator không bị đưa vào mỗi lần render. Frontend gọi service; service truy vấn SQLite hoặc artifact phù hợp. What-if là hành động mô phỏng lịch sử riêng khi submit, không đổi kết quả chính thức. Cấu trúc chi tiết có đường đọc trong `docs/SIMPLIFIED_ARCHITECTURE.md`.

## 4.3. Database và provenance

SQLite chứa Stores, Products, StoreProducts, WeeklySales, StockAvailability, RawInitialStates, Models/ModelArtifacts, Forecasts, InventoryPolicies, SimulationRuns, InventoryStates/Pipeline, PurchaseOrders, SimulationResults và ExperimentMetrics, cùng các bảng liên kết/provenance. Khóa Store–Product bảo toàn cặp thực tế; nguồn gốc được liên kết tới Artifacts.

**Hình 4.3. ERD nghiệp vụ giản lược. Nguồn: `database/schema.sql`.**

```mermaid
erDiagram
    Stores ||--o{ StoreProducts : has
    Products ||--o{ StoreProducts : has
    StoreProducts ||--o{ WeeklySales : observes
    StoreProducts ||--o{ StockAvailability : flags
    StoreProducts ||--o{ RawInitialStates : initializes
    Models ||--o{ ModelArtifacts : saves
    Models ||--o{ Forecasts : produces
    InventoryPolicies ||--o{ SimulationRuns : applies
    SimulationRuns ||--o{ PurchaseOrders : records
    SimulationRuns ||--o{ InventoryStates : snapshots
    InventoryStates ||--o{ InventoryPipeline : pending
    SimulationRuns ||--o{ SimulationResults : evaluates
    SimulationRuns ||--o{ ExperimentMetrics : summarizes
```

WeeklySales có PK (store_id, product_id, week_start); Forecasts thêm run/model/policy, origin, horizon, quantile vào khóa. CHECK ràng buộc target − origin = 7 × horizon, cutoff/flags_available_through không vượt origin. PurchaseOrders có status `simulated`. Schema dùng FK/unique/index để hỗ trợ integrity và truy vấn; physical inventory mới đối chiếu SQLite thật.

RawInitialStates khác InventoryStates generated. Khi xét tuần đầu, on-hand và hai slot hàng đến được lấy từ raw snapshot, không mặc định pipeline bằng 0. Đây cũng là một điểm được kiểm lại bằng công cụ nghiệm thu mới.

## 4.4. Hoạt động giải thích đặt hàng

**Hình 4.4. Activity giải thích đơn đã lưu. Nguồn: service quyết định và exporter.**

```mermaid
flowchart TD
    A[Chọn cấu hình và tuần đã lưu] --> B[Đọc tồn và pipeline đúng origin]
    B --> C[Đọc forecast H1-H3 đã lưu]
    C --> D[Tính lại target / base theo policy]
    D --> E{Khớp đơn đã lưu?}
    E -- Không --> F[Thông báo lỗi, không xuất sai]
    E -- Có --> G[Lọc / chọn dòng để giải thích]
    G --> H[Xuất toàn template 599 cặp]
```

**Hình 4.5. Sequence giữa người dùng, view, service và SQLite. Nguồn: source website hiện tại.**

```mermaid
sequenceDiagram
    participant U as Người dùng
    participant V as View đặt hàng
    participant S as Service
    participant D as SQLite
    U->>V: Chọn tuần và SKU
    V->>S: Lấy trace tại origin
    S->>D: Forecast, snapshot, pipeline, đơn cũ
    D-->>S: Dữ liệu có provenance
    S-->>V: Target, base, order đã đối chiếu
    U->>V: Chọn dòng / tải CSV
    V-->>U: Giải thích / file đầy đủ template
```

## 4.5. Website được giữ nguyên

Tổng quan hiển thị KPI và đối chiếu Benchmark; Phân tích dữ liệu dùng lịch sử; Dự báo có H1–H3/actual hậu kiểm/metric; So sánh có năm đại diện và tab đủ 16; Tồn kho có snapshot/pipeline/cost; Đặt hàng có trace, lọc Orders > 0 và CSV. Tooltip, màu sắc, logo, layout, responsive và launcher không được sửa trong nhiệm vụ hoàn thiện học máy.

Nguồn ảnh sáu trang chạy thật và kiểm thử hiện tại nằm ở báo cáo QA mới. Các cảnh báo phạm vi mô phỏng được giữ để người xem không hiểu là kho doanh nghiệp thực tế. Chi tiết thao tác dùng hướng dẫn Retail Analytics hiện hành.

# Chương 5. Kết quả thực nghiệm

## 5.1. Historical rolling validation

**Bảng 5.1. Sai số pooled H1–H3 trên historical OOF của bốn phương pháp tương ứng. Nguồn: `results/forecasting/metrics_overall.csv`, trích xuất và đối chiếu trong audit mới.**

| Mô hình | Số forecast | MAE (đv) | RMSE (đv) | WAPE (%) | Bias (đv) |
| --- | --- | --- | --- | --- | --- |
| catboost_raw_scale1 | 68.286 | 2,0270 | 7,1000 | 61,2293 | 0,0588 |
| croston | 68.286 | 2,0694 | 7,3984 | 62,5101 | 0,0022 |
| lightgbm_mask_scale1 | 68.286 | 2,0692 | 7,2778 | 62,5030 | 0,0969 |
| ma_26 | 68.286 | 2,0741 | 7,5532 | 62,6514 | -0,0268 |

Trong nhóm này, CatBoost Raw + Scaling có MAE thấp nhất; LightGBM Mask + Scaling và Croston rất gần nhau. Chênh lệch nhỏ không được diễn giải là có ý nghĩa thống kê khi chưa có kiểm định phù hợp. Official Benchmark không có OOF historical trong bộ so sánh này, nên không tạo hàng số 0 để bổ sung.

**Bảng 5.2. Sai số historical theo horizon. Nguồn: `results/forecasting/metrics_horizon.csv`.**

| Mô hình | H | MAE (đv) | RMSE (đv) | WAPE (%) |
| --- | --- | --- | --- | --- |
| catboost_raw_scale1 | 1 | 1,9700 | 7,3434 | 59,3097 |
| catboost_raw_scale1 | 2 | 1,9973 | 7,3423 | 60,3639 |
| catboost_raw_scale1 | 3 | 2,1136 | 6,5876 | 64,0280 |
| croston | 1 | 2,0406 | 7,1692 | 61,4355 |
| croston | 2 | 2,0765 | 7,4254 | 62,7557 |
| croston | 3 | 2,0911 | 7,5944 | 63,3452 |
| lightgbm_mask_scale1 | 1 | 2,0046 | 7,5466 | 60,3510 |
| lightgbm_mask_scale1 | 2 | 2,0616 | 7,4709 | 62,3053 |
| lightgbm_mask_scale1 | 3 | 2,1413 | 6,7922 | 64,8665 |
| ma_26 | 1 | 2,0595 | 7,4800 | 62,0042 |
| ma_26 | 2 | 2,0768 | 7,5676 | 62,7664 |
| ma_26 | 3 | 2,0859 | 7,6113 | 63,1872 |

Các horizon dùng cùng origins nhưng tập target dates lệch nhau. Không quy mọi chênh lệch H1/H3 thuần cho khoảng cách dự báo. Các hàng OOF chồng lấn cũng không phải các mẫu độc lập để bootstrap hoặc kiểm định thông thường.

## 5.2. Official Test: scope dự báo pooled

**Bảng 5.3. Sai số trên sáu origins × H1–H3 của năm cấu hình. Nguồn: `comparison.csv` của run `20261127T195727_7863611b`; tái tính từ Forecasts và actual.**

| EXP | Số forecast | MAE (đv) | RMSE (đv) | WAPE (%) | Bias (đv) |
| --- | --- | --- | --- | --- | --- |
| EXP01 | 10.782 | 1,6540 | 3,9498 | 55,2621 | 0,0580 |
| EXP02 | 10.782 | 1,8202 | 4,5740 | 60,8143 | 0,4418 |
| EXP03 | 10.782 | 1,7324 | 3,9922 | 57,8804 | 0,1067 |
| EXP06S | 10.782 | 1,7418 | 4,0404 | 58,1961 | -0,0579 |
| EXP05S | 10.782 | 1,6968 | 3,9724 | 56,6899 | -0,3086 |

Benchmark có MAE pooled 1,6540, thấp hơn LightGBM 1,7418 và CatBoost 1,6968 trong test đã có. CatBoost Raw + Scaling có Bias -0,3086, thiên thấp theo định nghĩa pred−actual trong phạm vi này. Kết quả không cho phép tuyên bố hai họ ML vượt mọi baseline hoặc suy ra nguyên nhân chỉ từ Bias.

**Hình 5.1. MAE pooled của năm cấu hình. Nguồn: chính Bảng 5.3, không phải thí nghiệm mới.**

![MAE pooled — sáu origins × H1–H3](../../graduation_final/evidence/20261203_final/render_02/figures/official_mae.png)

## 5.3. Chi phí và mức phục vụ

**Bảng 5.4. Inventory performance, score Week 3–8. Nguồn: cùng run chính thức; Average Inventory là tồn cuối trung bình/cặp–tuần.**

| EXP | Total EUR | Holding EUR | Shortage EUR | Fill (%) | TB tồn/cặp-tuần (đv) | Giảm cost (%) |
| --- | --- | --- | --- | --- | --- | --- |
| EXP01 | 4.334,0 | 3.256,0 | 1.078,0 | 89,7490 | 4,5298 | 0,0000 |
| EXP02 | 4.085,4 | 2.448,4 | 1.637,0 | 84,4332 | 3,4062 | 5,7360 |
| EXP03 | 4.012,4 | 1.939,4 | 2.073,0 | 80,2872 | 2,6981 | 7,4204 |
| EXP06S | 4.065,0 | 1.780,0 | 2.285,0 | 78,2712 | 2,4763 | 6,2067 |
| EXP05S | 4.290,0 | 1.519,0 | 2.771,0 | 73,6497 | 2,1132 | 1,0152 |

LightGBM giảm 269,0 EUR, tức 6,2067% so với Benchmark, nhưng fill rate giảm 11,4777 điểm phần trăm. Croston rẻ hơn LightGBM 52,6 EUR và có fill rate cao hơn trong cùng run. Benchmark giữ mức phục vụ cao nhất trong năm đại diện. Vì vậy cần trình bày cả phần có lợi và phần bất lợi.

**Hình 5.2. Cơ cấu chi phí. Nguồn: Bảng 5.4.**

![Chi phí lưu kho và thiếu hàng — Week 3–8](../../graduation_final/evidence/20261203_final/render_02/figures/cost_components.png)

**Hình 5.3. Quan hệ chi phí–phục vụ. Nguồn: Bảng 5.4.**

![Đánh đổi chi phí và mức phục vụ — Week 3–8](../../graduation_final/evidence/20261203_final/render_02/figures/cost_service.png)

Chi phí thấp có thể xuất phát từ giữ ít tồn hơn dù mất bán nhiều hơn, theo trọng số VN2. Khi so với Benchmark, khác biệt có cả forecast và policy, không thể quy toàn bộ hiệu ứng cho ML. Đề tài chưa đặt minimum fill constraint hoặc xác định preference thương mại khác trọng số benchmark.

## 5.4. Ảnh hưởng của scaling

**Bảng 5.5. Các ablation scaling đã lưu, cùng family/method và Order-up-to. Nguồn: `comparison.csv`, không tuning lại.**

| EXP | Mô hình | MAE pooled (đv) | Total EUR | Fill (%) |
| --- | --- | --- | --- | --- |
| EXP05 | catboost_raw_scale0 | 1,8708 | 4.715,8 | 74,8003 |
| EXP05S | catboost_raw_scale1 | 1,6968 | 4.290,0 | 73,6497 |
| EXP06 | lightgbm_mask_scale0 | 1,9708 | 4.853,6 | 76,0841 |
| EXP06S | lightgbm_mask_scale1 | 1,7418 | 4.065,0 | 78,2712 |

LightGBM mask có scaling giảm chi phí 788,6 EUR so với biến thể không scaling trong test này. CatBoost raw cũng giảm cost và MAE khi scaling, nhưng fill rate giảm. Hai kết quả là quan sát trong phạm vi thí nghiệm hữu hạn, không chứng minh scaling luôn tốt hơn. Params được tái sử dụng từ study family; không phải tuning độc lập tối ưu cho từng nhánh.

## 5.5. Dashboard không dùng cùng pooled scope

**Bảng 5.6. Metric dashboard khi toàn danh mục và chỉ target trong score Week 3–8. Nguồn: SQL projection đã tái đối chiếu.**

| EXP | Số forecast | MAE (đv) | RMSE (đv) | WAPE (%) | Bias (đv) |
| --- | --- | --- | --- | --- | --- |
| EXP01 | 8.985 | 1,6850 | 4,0849 | 56,0367 | 0,0372 |
| EXP02 | 8.985 | 1,8818 | 4,7942 | 62,5821 | 0,4315 |
| EXP03 | 8.985 | 1,7876 | 4,1951 | 59,4506 | 0,0987 |
| EXP05S | 8.985 | 1,7281 | 4,0596 | 57,4700 | -0,2680 |
| EXP06S | 8.985 | 1,7916 | 4,2141 | 59,5838 | -0,0282 |

Ví dụ Benchmark có MAE pooled 1,6540 nhưng MAE theo score window 1,6850. LightGBM tương ứng 1,7418 và 1,7916. Đây là khác tập hàng hỗ trợ, không phải tự sửa kết quả để khớp website. Actual của một tuần có thể xuất hiện trong nhiều forecast cells của các origins/horizons.

## 5.6. Chi phí tuần và phạm vi suy luận

**Bảng 5.7. Chi phí từng tuần, đơn vị EUR. W1–W2 là setup, chỉ W3–W8 cộng vào score. Nguồn: `weekly_costs.csv`.**

| EXP | W1 (EUR) | W2 (EUR) | W3 (EUR) | W4 (EUR) | W5 (EUR) | W6 (EUR) | W7 (EUR) | W8 (EUR) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EXP01 | 380,6 | 533,2 | 784,8 | 915,4 | 733,2 | 603,2 | 604,0 | 693,4 |
| EXP02 | 380,6 | 533,2 | 623,2 | 1.013,4 | 620,8 | 613,6 | 601,6 | 612,8 |
| EXP03 | 380,6 | 533,2 | 789,4 | 1.030,6 | 566,0 | 572,6 | 513,0 | 540,8 |
| EXP05S | 380,6 | 533,2 | 1.115,6 | 1.035,8 | 575,2 | 618,6 | 437,2 | 507,6 |
| EXP06S | 380,6 | 533,2 | 878,0 | 1.025,2 | 576,0 | 595,4 | 467,2 | 523,2 |

Không so sánh simulated initial state của historical validation với initial state chính thức như thể hai nguồn giống nhau. Historical dùng warm-up và cùng state giả định giữa các phương pháp; Official dùng snapshot được cấp; What-if là scenario lịch sử riêng.

Thời gian test ngắn, dữ liệu gián đoạn và thiếu biến ngoại sinh có thể làm thứ hạng thay đổi giữa validation và test. Đây là các giới hạn/giả thuyết có cơ sở phương pháp; đồ án chưa có thí nghiệm nhận diện nhân quả riêng. Năm đại diện và cả kết quả bất lợi được giữ, không loại SKU khó để cải thiện metric.

# Chương 6. Kiểm thử và đánh giá hệ thống

## 6.1. Phương pháp QA — cập nhật Graduation Release

Baseline giao diện `b3712b1c` được giữ nguyên. Bằng chứng full snapshot trước release có 336 pass, 0 fail/error/skip; XML được đối chiếu collection ID và exit0. Source thực thi/config/CSS hiện hành khớp snapshot. Đây là xác minh lại bằng chứng đã chạy, không nói full suite vừa chạy lại trong release. Full root giữ 333 pass, 2 fail và 1 error do 20 references thay vì 18; chưa đạt profile root. Hai UI design files giữ nguyên vì liên quan baseline/evidence và công cụ; không sửa frozen guard hoặc test.

Release chạy mới 44 test giao diện và 7 regression tests cho CLI kiểm inventory; cả hai profile đạt. Playwright chạy ứng dụng thật: sáu trang 1440×900, 45 thao tác và 12 CSV. Lượt browser đầu fail tại assertion legend chờ cố định; probe và bản harness riêng sửa đồng bộ bằng chờ trạng thái thật, giữ tiêu chí. Không sửa ứng dụng hay che log thất bại. QA đầy đủ và provenance tại `reports/final_release/20261204_b3712b1c/`.

## 6.2. Dữ liệu, model và tính đúng số

Kiểm chứng trước release (giữ bằng chứng gốc) đã đối chiếu 165 bundles với metadata training/cutoff và các trial có sẵn. Tái suy luận 3.594 forecast bằng sáu final bundles đại diện tại origin đầu cho kết quả khớp dự báo đã lưu; đây là kiểm tra inference, không train hoặc phát sinh quyết định Official mới.

Order-up-to được tính lại độc lập từ forecast, on-hand và pipeline cho 14.376 quyết định của bốn cấu hình chính. Week 0 dùng RawInitialStates. Parity chính thức tái chấm cùng các đơn đã lưu, giữ tolerance số học và cùng demand path. Không lấy repeated rescoring làm một mẫu kiểm thử khoa học độc lập mới.

Database được kiểm integrity/FK, nguồn Artifacts, quantities, pipeline, cumulative costs và metrics. Chữ số ở Chương 5 có source, selector, SHA và định dạng lưu trong bindings mới. Bảng/hình được dựng từ nguồn thật; các ví dụ tính tay trong tài liệu sinh viên được ghi rõ là minh họa công thức.

## 6.3. Website và CSV

Source website/cấu hình/launcher giữ nguyên so với baseline release b3712b1c; không áp dụng tuyên bố 55 file bất biến của baseline giao diện cũ cho lần redesign Antigravity. Release kiểm mới SQLite integrity/FK và 372 registry hashes; SHA database 3d2c374a32bc3bdbdc9f774a4e68f63b20607a8f97d0356e8f8a60d3c3e5d4c7 không đổi. Chạy thật đủ sáu trang, kiểm filter/reset, forecast H1–H3, các bảng và biểu đồ, tìm kiếm rỗng, chọn dòng và export. CSV giữ đủ 599 cặp khi bảng đang lọc. Ảnh thật được lưu và rà soát ở báo cáo QA, không dùng mockup thay kiểm thử.

Ứng dụng local đọc tài sản đã có; không thực hiện clean retraining ở lượt này. Các tests mô hình dùng fixtures nhỏ để kiểm contract không thay thế bundles nghiên cứu. Hạn chế cold deep-link của baseline được giữ và hướng dẫn mở launcher/URL gốc trước khi chuyển sidebar. Chưa chứng nhận toàn diện accessibility hoặc vận hành nhiều người dùng.

## 6.4. Độ tin cậy và giới hạn

Kết quả được hỗ trợ bằng dữ liệu đầy đủ cặp, validation theo thời gian, tests leakage, parity và truy vết artifacts. Tuy nhiên Official Test đã tiếp xúc qua tái lập benchmark/parity từ các phase trước và có run kỹ thuật thất bại đã công khai. Không thể gọi đây là unseen external test hoàn toàn mới. Ngân sách HPO nhỏ, test ngắn và không có trường hợp kinh doanh ngoài VN2 làm giảm khả năng khái quát.

Source V1 có knobs hardcode, giới hạn ADI khi missing và trường hợp CatBoost từ chối toàn global training pool có target hằng. Những vấn đề này được công khai, không sửa âm thầm rồi dùng lại kết quả cũ như phương pháp mới. Bản sửa ADI riêng chưa thay vào trọng số. Đồ án không chứng minh imputation phục hồi chính xác latent demand, không có global optimum policy và chưa triển khai Monte Carlo.

Các kiểm tra hiện tại chứng minh hệ thống nghiên cứu local hoạt động trong phạm vi đã thử. Chúng không thay thế duyệt nội dung của giảng viên, kiểm tra đạo văn, dàn trang theo trường hoặc năng lực giải thích của sinh viên qua rehearsal.

# Chương 7. Kết luận và hướng phát triển

## 7.1. Trả lời câu hỏi nghiên cứu

**RQ1:** Trong nhóm historical chính, CatBoost Raw + Scaling có MAE thấp nhất ở bảng đã trình bày; trên Official pooled, Benchmark có MAE tốt hơn hai cấu hình ML đại diện. Vì vậy lợi ích của ML có điều kiện theo mẫu/scope, không phải vượt trội phổ quát.

**RQ2:** Order-up-to biến forecast thành lượng đặt nguyên không âm có xét pipeline. LightGBM giảm cost so Benchmark nhưng giảm fill rate; Croston có cost thấp hơn và fill cao hơn LightGBM trong run này. Bằng chứng yêu cầu thảo luận đánh đổi, không cho phép kết luận giảm cost là cải thiện đồng thời mọi mục tiêu.

**RQ3:** Hệ thống có pipeline, model artifacts, simulator/SQLite và website sáu trang đã được kiểm trên máy hiện tại. Trace đơn, CSV và bindings giúp người dùng đi từ số trên màn hình về nguồn. Khả năng tái lập bằng tài sản bàn giao được hỗ trợ, nhưng bare clone, nền tảng khác và triển khai công khai chưa được bảo đảm.

## 7.2. Đóng góp và phạm vi hoàn thành

Đóng góp chính là áp dụng hai họ ML vào pipeline đa chuỗi/đa horizon, đối chiếu baseline, quản lý pipeline tồn kho và xây DSS giải thích được bằng dữ liệu thật. Nhiệm vụ hoàn thiện thu gọn đường đọc và báo cáo về năm cấu hình, giữ toàn bộ 16 cấu hình và bằng chứng khoa học gốc. Không phát minh thuật toán mới hoặc tuyên bố tính mới toàn cầu.

## 7.3. Hướng phát triển có điều kiện

Nếu có yêu cầu và nguồn lực mới, có thể xây protocol phiên bản mới để tổng quát hóa knobs, xử lý missing/constant pool, nghiên cứu thêm biến ngoại sinh, ràng buộc phục vụ và đánh giá trên unseen data. Đây là đề xuất tương lai, không phải phần đã triển khai trong báo cáo. Không tự mở rộng sang Phase 14–20 hoặc thêm thuật toán chỉ để tăng số lượng.

Trước nộp cần nhận mẫu trường, thông tin hành chính, duyệt giảng viên, dàn trang và diễn tập demo/thuyết trình. Danh sách và trạng thái cụ thể ở `docs/FINAL_CHECKLIST.md` và hướng dẫn bảo vệ mới; chưa đánh dấu hoàn thành các bước này.

## Tài liệu tham khảo và phụ lục

Bibliography rút gọn: [BIBLIOGRAPHY.md](../../graduation_final/BIBLIOGRAPHY.md). Bibliography đầy đủ và hồ sơ nguồn gốc: [bản gốc Phase 12](../../thesis/BIBLIOGRAPHY.md). Không có citation hoặc DOI được tạo mới để lấp nội dung.

Phụ lục nâng cao giữ nguyên: [Data Dictionary](../../../docs/DATA_DICTIONARY.md), [feature dictionary](../../../docs/FEATURE_DICTIONARY.md), [model cards](../../../docs/MODEL_CARDS.md), [experimental results](../../../docs/EXPERIMENT_RESULTS.md), [schema](../../../database/schema.sql), [giới hạn](../../../docs/KNOWN_LIMITATIONS.md) và toàn bộ bản thảo đầy đủ. Các phần SBA/ETS/seasonal naive, quantile/SHAP chuyên sâu, ABC–XYZ/SBC và policy bổ sung có thể được dẫn khi hội đồng hỏi, không biến thành trọng tâm thuyết trình chính.

# Phụ lục R. Giao diện phần mềm chốt release

**Hình R.1. Tổng quan hệ thống, Chrome 1440×900. Nguồn: Playwright chạy trực tiếp trên baseline b3712b1c, run Graduation Release.**

![Tổng quan hệ thống](figures/overview.png)

**Hình R.2. Phân tích dữ liệu, Chrome 1440×900. Nguồn: Playwright chạy trực tiếp trên baseline b3712b1c, run Graduation Release.**

![Phân tích dữ liệu](figures/analysis.png)

**Hình R.3. Dự báo nhu cầu, Chrome 1440×900. Nguồn: Playwright chạy trực tiếp trên baseline b3712b1c, run Graduation Release.**

![Dự báo nhu cầu](figures/forecast.png)

**Hình R.4. So sánh mô hình, Chrome 1440×900. Nguồn: Playwright chạy trực tiếp trên baseline b3712b1c, run Graduation Release.**

![So sánh mô hình](figures/compare.png)

**Hình R.5. Quản lý tồn kho, Chrome 1440×900. Nguồn: Playwright chạy trực tiếp trên baseline b3712b1c, run Graduation Release.**

![Quản lý tồn kho](figures/inventory.png)

**Hình R.6. Đề xuất đặt hàng, Chrome 1440×900. Nguồn: Playwright chạy trực tiếp trên baseline b3712b1c, run Graduation Release.**

![Đề xuất đặt hàng](figures/orders.png)

Ảnh hiển thị trạng thái mặc định; không thay thế bằng chứng filter, H1–H3, tab16, trace và CSV trong browser_final. Sơ đồ kiến trúc/ERD/luồng dự báo/đặt hàng ở `diagrams/`; manual, checklist và demo ở `docs/release/`.
