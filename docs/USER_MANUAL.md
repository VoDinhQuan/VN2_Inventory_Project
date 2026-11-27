# Hướng dẫn sử dụng — Retail Inventory Intelligence · VN2

Phiên bản Phase 10, 28/11/2026. Ứng dụng tiếng Việt chạy local, đọc dữ liệu/thực nghiệm đã kiểm chứng. Tồn kho, lost sales và đơn đặt là **mô phỏng**, không phải tồn kho doanh nghiệp thời gian thực. Không gửi đơn cho nhà cung cấp.

## 1. Chạy ứng dụng

Mở PowerShell tại thư mục dự án:

```powershell
.venv\Scripts\python.exe -m streamlit run dashboard/app.py
```

Mở địa chỉ Streamlit in ra, mặc định `http://127.0.0.1:8501`. Dừng bằng Ctrl+C. Python 3.11.9, Streamlit 1.67.0 và Plotly 7.2.0 thuộc môi trường đã dùng. Thư viện gốc đã khóa ở `requirements-phase6-lock.txt`; snapshot môi trường Phase10 ở `requirements-phase10-lock.txt` (có thêm công cụ type check). Không cần huấn luyện lại model để chạy app.

Yêu cầu có `database/vn2.sqlite3`, reference và artifacts Phase 5–8. Nếu chưa có DB:

```powershell
.venv\Scripts\python.exe scripts/init_database.py
.venv\Scripts\python.exe scripts/import_results.py --include-validation
```

Importer không tạo dữ liệu giả, không train/replay, không ghi đè snapshot khác. Đổi DB bằng `VN2_DB_PATH` hoặc CLI importer `--db`; đường tương đối của DB tính từ project root. Các model/data/artifacts cần giữ đúng đường tương đối trong workspace. App không tự import hoặc sửa database khi mở trang.

## 2. Bộ lọc và quy ước chung

Sidebar có mô hình/chính sách theo experiment, cửa hàng, sản phẩm và phạm vi tuần. Product options phụ thuộc cửa hàng để không chọn cặp không tồn tại. Lựa chọn giữ qua các trang; đổi cửa hàng sẽ bỏ lựa chọn product nếu cặp không hợp lệ. Ngày lọc theo business week bắt đầu thứ Hai.

App dùng `st.navigation` tường minh; các script trang nằm dưới `dashboard/pages/views/` để tránh auto-discovery `pages/*.py` của cơ chế cũ. Bộ lọc dùng session persistence của Streamlit, không phụ thuộc việc một trang có hiển thị lại widget riêng hay không.

- Tổng quan/so sánh cost: giao khoảng ngày chọn với score window của run (official Week3–8); setup Week1–2 không gộp vào score.
- Khám phá/chất lượng/nhu cầu: lịch sử mặc định; trang Khám phá có opt-in test đã công bố để hậu kiểm.
- Forecast: origin là tuần hoàn tất gần nhất đã biết; bảng target có H1–H3. Actual sau origin chỉ là hậu kiểm. Origin options giao với target/date filter.
- Đề xuất đặt: origin options phải có decision week trong khoảng ngày chọn. Các KPI/table lọc SKU; submission tải xuống vẫn giữ toàn bộ cặp của template.
- What-if/grid: chỉ historical trong bộ lọc; model ở sidebar là tham chiếu, bộ dự báo của kịch bản là MA26 cố định. Không dùng final weights fit 157 tuần để backcast quá khứ.
- Global importance/SHAP và checksum là thuộc toàn mô hình/snapshot; nhãn trên trang nói rõ không phải giải thích riêng SKU hay kiểm tra chỉ subset.

Biểu đồ Plotly hỗ trợ hover, zoom/pan, tắt/mở chuỗi trong legend và tải ảnh qua toolbar. Bảng có thể sắp xếp/tra cứu bằng native Streamlit. Các số liệu có đơn vị; WAPE/fill/cost reduction trong bảng là tỷ lệ, KPI phần trăm đã nhân100. Không cộng actual_sum qua các horizon như các nhu cầu độc lập.

## 3. Hướng dẫn từng trang

| Trang | Cách sử dụng và ý nghĩa |
|---|---|
| 1. Tổng quan hệ thống | Xem số cửa hàng/sản phẩm/cặp thực trong bộ lọc; cost/holding/shortage/fill/lost/reduction và chi phí theo tuần. Reduction so EXP01 trên cùng SKU/tuần. Cost thấp hơn không bảo đảm fill tốt hơn. |
| 2. Khám phá dữ liệu | Xem raw observed sales theo tuần/cửa hàng/sản phẩm/hierarchy; tùy chọn test hậu kiểm. Tải đủ dữ liệu đã lọc, dù bảng chỉ preview tối đa500 dòng. |
| 3. Chất lượng dữ liệu | Xem missing sales/flags, duplicate, negative, zero và flag False; bảng chéo chỉ rõ zero khác stockout. Nhấn Kiểm tra checksum để đối chiếu registry. Không có thao tác tự impute/xóa outlier. |
| 4. Phân tích nhu cầu | Xem ADI/CV², Smooth/Erratic/Intermittent/Lumpy, ABC sản lượng và XYZ. Fit mô tả trên danh mục trong khoảng ngày rồi lọc SKU; ABC không xếp lại thành A khi chọn một SKU. Không dùng các nhãn này cho modeling folds. |
| 5. Dự báo nhu cầu | Chọn model qua sidebar, origin, chuỗi chi tiết và lookback. Xem historical sales, actual hậu kiểm, H1–H3, quantiles nếu có, metric theo horizon và global importance. EXP08 có quantile artifacts lưu; các run không có sẽ thông báo, không dựng interval giả. |
| 6. Quản lý tồn kho | Chọn snapshot cuối tuần mô phỏng; xem on-hand, pipeline/arrival, inventory position và trajectory. Không diễn giải snapshot mới nhất là kho realtime. |
| 7. Đề xuất đặt hàng | Chọn origin; app dựng arithmetic từ state/pipeline/forecast đã biết, kiểm tra khớp submission. Xem target/base/forecast/đề xuất/risk và giải thích. Tải VN2 CSV đầy đủ template, kể cả khi bảng đang lọc một SKU. |
| 8. Mô phỏng và tối ưu chính sách | So cost–service của official experiments đã lưu; nhấn so sánh5candidate lịch sử để chạy MA26 grid hữu hạn. Cùng demand và rule warm-up; không tự ghi tham số hoặc sửa experiment chính thức, không global optimum. |
| 9. So sánh mô hình | Xem mọi experiment, MAE/RMSE/WAPE/Bias và cost/service/reduction theo bộ lọc. Dữ liệu forecast pooled và official score có thể khác phạm vi tuần; tương quan chỉ mô tả. |
| 10. Phân tích What-if | Đổi holding, shortage, L1–3, safety, coverage, quantile và policy trong form; nhấn Chạy mô phỏng. So baseline lịch sử và scenario; tải ZIP riêng. Đổi bộ lọc sau chạy sẽ báo stale, yêu cầu chạy lại. |
| 11. Giải thích mô hình | Xem global tree importance hoặc mean absolute SHAP từ mẫu Phase6 đã lưu. Baselines hiển thị công thức thay cho importance giả. Xem version/cutoff/config; SHAP không nhân quả, không local SKU explanation nếu artifact không có. |
| 12. Xuất báo cáo và giới thiệu | Tải ZIP comparison/inventory/forecast đã lọc và provenance JSON chứa run/model/policy/origins/scope/hash. Tải manual; xem giới hạn/prior exposure. |

## 4. Diễn giải đề xuất đặt hàng

Inventory position = on-hand + tổng pipeline, không trừ backorder vì bài toán lost sales. Projection tuần nhận hàng mô phỏng nhu cầu forecast trong lead time, chặn tồn ở0 và cộng các receipts đã biết. Target tùy policy; đơn không âm/nguyên. Official benchmark dùng round của source gốc và coverage4; các policy còn lại dùng ceil theo Phase7/8.

H1/H2/H3 tính từ origin; quyết định Week k có origin Week k−1 và hàng mới tới Week k+2, tương ứng H3. Risk hiển thị là **rủi ro dự tính theo forecast**, không phải lost sales tương lai đã biết. Lời giải thích dùng mọi cặp trước khi lọc để tránh làm đổi global benchmark seasonality. Nếu arithmetic không khớp đơn đã lưu, app báo lỗi và không xuất trace sai.

EXP08N không lưu q riêng trong DB; khi cần giải thích, app inference từ frozen artifacts với cả point/quantile flags cutoff Week0, cache kết quả và không fit. Kiểm tra checksum model trước khi nạp; resource có lock cho inference caches. Nếu thiếu bundle, báo lỗi thay vì lấy q của scenario có flags mới.

CSV submission có đúng `Store,Product,Orders`, đúng thứ tự full template. Tải ở trang Đề xuất là bộ đơn đã chấm, không là đặt mua thật. What-if export không được trình bày như submission chính thức.

## 5. What-if và finite candidate grid

Phạm vi historical only: 26 tuần donor cho MA26/empirical uncertainty, 26 tuần warm-up từ zero, sau đó8/13/20tuần evaluation. Cần tối thiểu52+evaluation tuần liên tục; thiếu quan sát, fractional/negative demand bị từ chối, không tự điền.

Baseline lịch sử: MA26, L2, order-up-to coverage3, holding0,2/shortage1 theo cấu hình cơ sở. Các con số này là **tham số**, không phải metrics cố định. Scenario dùng cùng historical demand path và rule warm-up MA26 protection L+1. Khi lead time đổi, warm-up/pipeline phù hợp từng L, không tái dùng official initial state L2. Warm-up chung rule giữa policies, nhưng L khác có state khác; không tuyên bố đây là pure causal lead-time effect.

Safety factor dùng ở Safety Stock/Projected. Coverage dùng fixed WOS/order-up-to/Safety/Projected. Quantile dùng policy phân vị; q lấy từ phân phối thực nghiệm sales26tuần quá khứ, không tự nhận là LightGBM quantile đã calibrated. MA26 có forecast hằng số cho horizon dài hơn H3; không bịa ML H4. Trong evaluation đặt mỗi tuần, hàng cuối kỳ còn pipeline được báo riêng, không thêm salvage/terminal charge. Đây không phải quy tắc stop orders Week6 của Official Test.

Kết quả và tham số đã áp dụng được lưu trong session/cache, không ghi đè DB/reference/model/official artifacts. Form chỉ chạy khi nhấn nút; đổi bộ lọc không huấn luyện và không tự chạy simulation. Finite grid5candidate chỉ tìm tốt nhất trong tập, không global optimum và không chọn lại model/policy bằng Official Test.

## 6. KPI và tính trung thực

- Total cost = holding + shortage trong score/evaluation window đã ghi.
- Fill rate = tổng served / tổng demand; demand=0 thì không xác định, không ép100%.
- Lost sales = demand không phục vụ trong simulator, không chuyển thành backlog.
- Cost reduction = 1 − cost/benchmark cost cùng phạm vi; benchmark cost0 thì không xác định.
- MAE/RMSE/Bias theo đơn vị; Bias=prediction−actual. WAPE=Σabsolute errors/Σactual, mẫu số0 thì không xác định.
- Observed sales không phải true demand; stockout flag False không cho biết lost demand thực. Masking/imputation là phương pháp xử lý/ước lượng, không bằng chứng phục hồi chính xác nhu cầu mất.

Phase8 test đã được quan sát, có technical rerun được giữ và công khai. Dashboard đọc lại kết quả, không tạo kiểm thử độc lập mới. Không xóa các SKU khó hoặc che các model không vượt benchmark.

## 7. Xử lý lỗi và kiểm thử

Không có dữ liệu: mở rộng ngày hoặc chọn lại cặp thực. Thiếu DB/artifact/schema sai: app hiển thị hướng dẫn, không tạo dữ liệu thay thế. Sai checksum: xác minh nguồn/restore snapshot trước sử dụng. Kịch bản không đủ lịch sử: chọn khoảng rộng hơn hoặc giảm evaluation weeks.

Cache data có TTL900giây, bounded entries và DB revision key; mỗi query mở connection read-only riêng. Không giữ shared SQLite connection qua threads. Muốn thay snapshot hãy dừng app, chuẩn bị DB mới đúng version, khởi động lại; không chỉnh DB đang dùng để ép KPI.

```powershell
.venv\Scripts\python.exe -m pytest -q
.venv\Scripts\python.exe -m mypy dashboard --ignore-missing-imports --follow-imports=silent --explicit-package-bases
```

Kết quả AppTest, real-server smoke, browser verification (nếu thực hiện được), runtime và giới hạn thực tế được ghi trong `docs/PHASE10_REPORT.md` và `reports/dashboard/`. Headless test không tự chứng minh chất lượng trực quan; báo cáo sẽ phân biệt rõ từng mức kiểm tra.

Phase11 làm rõ provenance: importance/SHAP hiện lưu từ **rolling OOF H1**, fit cutoff 11/03/2024, sample origin 18/03/2024; không phải importance của final weights dù metadata final model xuất hiện cùng trang. Xem caption phiên bản tại trang Dự báo/Giải thích và `reports/qa/CODE_REVIEW.md`. Empty selection và thiếu model/results đã được thêm regression tests; không tạo dữ liệu thay thế.
