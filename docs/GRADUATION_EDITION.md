# VN2 Intelligence — Graduation Edition

## Professional Graduation Edition — 03/12/2026

Phiên bản mới trên `ui/professional-graduation-edition`, base `a170dd4e`: giữ6trang nhưng nâng cấp shell/logo/cards/visualizations/businessinsights và giải thích order theo dòng được chọn. Launcher `run_dashboard.bat` nay mở `dashboard/graduation_app.py`; Enterprise12trang vẫn dùng `dashboard/app.py` để đối chiếu. Không đổi nghiên cứu/models/simulator/policies/database. Nội dung ngày02/12 bên dưới được giữ làm lịch sử baseline; tài liệu hiện hành: [User Manual](USER_MANUAL_GRADUATION.md), [Design System](UI_DESIGN_SYSTEM.md), [Implementation](../reports/graduation_ui/IMPLEMENTATION_REPORT.md) và [QA](../reports/graduation_ui/QA_REPORT.md).

Các phần bổ sung: overview4cards có icon/help +cost–service/nhận xét; analysis7summarymetrics/3charts; forecast3cardsH1–H3/lookback/vùng dự báo/bảng sai số; comparison4mục tiêu độc lập/4charts/tab16configs; inventory3charts/forecast tại snapshot có thểN/A/trạng thái tuần theo quy tắc; order4KPI/selectiontable/giải thích mộtSKU/tải CSVfulltemplate. Full-data table cósearch/export và status highlighting có ý nghĩa; advancedSHAP/checksum/What-if vẫnlazy. Insights chỉ mô tả, không suy nguyên nhân hay lựa chọn mới trên test.

## Mục tiêu và phạm vi

Ứng dụng hỗ trợ quyết định tồn kho ở mức đồ án đại học: đọc dữ liệu, xem dự báo Machine Learning đã lưu, so sánh kết quả mô phỏng và giải thích đơn đặt hàng. Giao diện mới gồm 6 trang, tái sử dụng backend V1 và UI Enterprise `36a8658d`. Không triển khai nghiên cứu Phase14–18, ERP, xác thực tài khoản, đơn thương mại hoặc huấn luyện mới. Dữ liệu mô phỏng không là tồn kho doanh nghiệp thời gian thực.

Nhánh riêng `ui/graduation-edition`; thay đổi chưa commit của người dùng không tồn tại ở thời điểm bắt đầu. Không merge/push. Nguồn dữ liệu gốc, models, simulator/policies/config đã khóa, database và Official Test được kiểm SHA trước/sau; số liệu UI lấy từ database/artifacts, không có random/demo/hardcoded KPI.

## Từ 12 trang xuống 6 trang

| Trang Enterprise cũ | Graduation Edition | Chức năng được giữ |
|---|---|---|
| Tổng quan | 1. Tổng quan | 4 KPI, chi phí tuần, cơ cấu chi phí, sản phẩm cần chú ý |
| Khám phá dữ liệu | 2. Phân tích dữ liệu | Doanh số lịch sử, bảng và tải CSV |
| Chất lượng dữ liệu | 2. Phân tích dữ liệu | Zero/cờ kho; checksum trong chi tiết |
| Phân tích nhu cầu | 2. Phân tích dữ liệu | Phân đoạn SBC/ABC–XYZ trong chi tiết |
| Dự báo | 3. Dự báo nhu cầu | Saved H1–H3, actual hậu nghiệm, MAE/RMSE/WAPE |
| So sánh mô hình | 4. So sánh mô hình | 5 đại diện, toàn bộ16 trong chi tiết và CSV |
| Giải thích mô hình | 4. So sánh mô hình | Feature importance/SHAP đã lưu trong mục nâng cao |
| Quản lý tồn kho | 5. Quản lý tồn kho | Tồn mô phỏng, pipeline, lost sales, chi phí snapshot |
| Đề xuất đặt hàng | 6. Đề xuất đặt hàng | Trace đúng policy, full-template CSV |
| Mô phỏng/chính sách | 4 và 6 | Kết quả tất cả policy và trace policy nâng cao; grid đầy đủ vẫn ở Enterprise |
| What-if | 6. Đề xuất đặt hàng | Expander gọi lại mô phỏng lịch sử hiện có |
| Xuất báo cáo/giới thiệu | 2,4,6 và tài liệu này | CSV lịch sử/so sánh/đơn; export ZIP/manifest chuyên sâu vẫn ở Enterprise |

Không xóa hoặc sửa 12 views cũ. Để dùng lại toàn bộ chức năng nâng cao, chạy entry Enterprise, không cần rollback database hay models.

## Kiến trúc gọn

```mermaid
flowchart LR
    UI[graduation_app.py: menu và 3 filters] --> Views[graduation/views.py: 6 views]
    Views --> Components[Components và theme hiện có]
    Views --> Queries[services/graduation.py: ghép dữ liệu trình bày]
    Queries --> Data[services/data.py: SQLite chỉ đọc và cache]
    Views --> Decisions[services/decisions.py: trace đã kiểm chứng]
    Views --> Whatif[What-if lịch sử hiện có]
    Data --> DB[(SQLite V1)]
    Decisions --> Assets[Forecasts / policy / model artifacts đã khóa]
```

Backend nghiên cứu và schema SQLite không đổi. Đổi bộ lọc chỉ truy vấn/cache hoặc tính metric trên dữ liệu đã lưu, không fit model. What-if là mô phỏng lịch sử có nút submit; trace chỉ giải thích quyết định cũ và đối chiếu lại lượng đặt, không gửi đơn hoặc sửa kết quả.

## Cài đặt và chạy

Python đã dùng: 3.11.9 trong `.venv`; môi trường/dependency/assets theo README và REPRODUCIBILITY_GUIDE. Nếu cài mới trên Windows, kiểm tra phiên bản trước:

```powershell
py -3.11 --version
py -3.11 -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements-runtime.txt
.venv/Scripts/python.exe -m pip check
.venv/Scripts/python.exe -m streamlit run dashboard/graduation_app.py --server.address=127.0.0.1
```

Không tạo lại `.venv` nếu đang dùng. Bare clone chưa đủ models/results/DB: cần asset bundle đã kiểm chứng. Khi thiếu database, dùng hướng dẫn bàn giao/khôi phục, không chạy lại Official Test hoặc train để tự thay assets. Có thể đặt `VN2_DB_PATH` theo README cho bản DB hợp lệ. Không có dependency mới cho edition này.

Rollback UI: `.venv/Scripts/python.exe -m streamlit run dashboard/app.py --server.address=127.0.0.1`. Tài liệu nghiên cứu và USER_MANUAL_UI_V2 vẫn nguyên vẹn.

## Hướng dẫn 6 chức năng

1. **Tổng quan**: chọn cửa hàng, sản phẩm và thời gian. Chi phí/Fill rate mặc định là đối chứng Official Benchmark, giao với score weeks3–8; Fill rate = tổng served/tổng simulation demand. Số cửa hàng/sản phẩm là số trong danh mục phù hợp bộ lọc SKU. Thời gian không chứa score window thì chi phí hiển thị chưa có, không dùng số0 giả. Bảng cần chú ý xếp theo lost sales trong phạm vi, không phải dự báo gian hàng đang thiếu hiện tại.
2. **Phân tích dữ liệu**: chỉ lịch sử đến08/04/2024; xem doanh số, zero ratio và tỷ lệ cờ còn hàng trên flags đã biết. Zero không tự suy là stockout; cờ False không cho biết lost demand. Bảng/CSV lịch sử giữ dữ liệu gốc. SBC/ABC–XYZ toàn lịch sử chỉ mô tả, không được dùng như nhãn fit trước cho backtest. Checksum và metadata mở khi cần.
3. **Dự báo nhu cầu**: chọn một trong5 cấu hình đại diện, chuỗi thực Store–Product và origin hợp lệ. Bộ lọc ngày chọn target weeks, origin chỉ được chọn khi có đủ H1–H3 trong phạm vi; không ghép thiếu bằng số0. Lịch sử tối đa26 tuần đã biết trước origin; Actual sau origin là hậu nghiệm. MAE/RMSE/WAPE tính trên chuỗi và toàn bộ origins trong filter, không chỉ3 điểm đang xem; WAPE khi tổng actual=0 là N/A. Không có nút “train mới”.
4. **So sánh mô hình**: 5 cấu hình được chọn theo yêu cầu đại diện phương pháp, không theo kết quả tốt nhất: EXP01 Official Benchmark; EXP02 MA26; EXP03 Croston; EXP06S LightGBM Mask+Scaling; EXP05S CatBoost Raw+Scaling. Cost và accuracy cùng giao với score window3–8 và cùng filter SKU; accuracy gộp các forecast cells, nhiều horizon/origin có thể chung actual. Toàn bộ16, gồm kết quả bất lợi, ở expander/CSV. Không tái chọn policy theo test hoặc gọi cost thấp là service cao. Importance/SHAP là mẫu Rolling OOF H1 lịch sử, không là lời giải thích final model/đơn hàng hiện tại.
5. **Quản lý tồn kho**: chọn cấu hình và snapshot cuối tuần. Tồn/pipeline là tại snapshot; lost sales và chi phí là trong tuần đó. Biểu đồ theo tuần trong filter có thể bao gồm setup weeks1–2; không gọi tổng này là score3–8. Average/terminal states không bị nhập nhằng với tồn thực tế.
6. **Đề xuất đặt hàng**: mặc định MA26 + Order-up-to. Thời gian lọc theo tuần ra quyết định1–6, origin là tuần trước đó, nhận đầu origin+3 với lead time2. Tồn vị thế = on-hand + toàn bộ pipeline. Với Order-up-to, order=ceil(max(target−inventory_position,0)); target theo coverage/weights đã khóa, không thay bằng projected inventory. Các policy khác dùng đúng inventory base và rounding do service trả về; benchmark có quy ước rounding riêng. Cảnh báo thiếu là ước tính theo forecast. CSV VN2 luôn đủ toàn bộ cặp template đúng thứ tự, dù bảng chỉ xem SKU lọc; không điền các cặp ẩn thành0. Chính sách khác và What-if nằm trong expander. What-if vẫn truy cập được khi chọn lịch sử không có đơn Official, dùng MA26 past-only/warm-up theo service cũ, không thay Official results.

Ba bộ lọc chung giữ state khi chuyển trang; đổi cửa hàng làm lựa chọn sản phẩm không hợp lệ trở về “Tất cả”. Không có global Phase/run/segment controls trong luồng chính. Model chỉ chọn ở trang cần thiết; không có đăng nhập hoặc nghiệp vụ thanh toán/ERP.

## Demo 3–5 phút

- 0:00–0:40: Tổng quan, giải thích bốn KPI và nhãn mô phỏng; chỉ trade-off chi phí lưu/thiếu.
- 0:40–1:15: Phân tích dữ liệu, chọn một cửa hàng, xem xu hướng/zero và nhắc sales≠latent demand.
- 1:15–2:00: Dự báo, chọn sản phẩm/origin và giải thích H1–H3; metrics là sai số quan sát đã lưu.
- 2:00–2:45: So sánh5 đại diện, mở16 cấu hình để chứng minh không che kết quả bất lợi.
- 2:45–3:25: Tồn kho mô phỏng và pipeline của snapshot.
- 3:25–4:20: Đơn Order-up-to, giải thích target−inventory position, tải CSV và nhắc full-template.
- Nếu còn thời gian: mở What-if lịch sử hoặc importance/SHAP; không cần làm cả hai để tránh quá5 phút.

## Kiểm thử và giới hạn

Lệnh test phần mềm mới: `.venv/Scripts/python.exe -m pytest -q tests/test_graduation_edition.py`. Full-suite/HTTP/browser/frozen-hash evidence và các lỗi phát triển được giữ trong `reports/graduation_edition/20261202_graduation/`; kết quả thực tế ở mục nghiệm thu bên dưới. Script QA dùng output-dir mới và từ chối ghi đè output cũ.

Giới hạn: hỗ trợ local trên Windows; chưa chứng nhận clean install lại trên máy khác, nhiều người dùng, bảo mật production hoặc retailer real-time. V1 research limitations và19findings gốc không được giải quyết bằng thay UI. Không có kết quả nghiên cứu V2. HTML/DOM checks không thay thế kiểm tra thị giác; chỉ tuyên bố đã xem những ảnh được mở kiểm tra thực tế. Kiểm thử What-if sử dụng simulation lịch sử, không tối ưu Official Test.

## Nghiệm thu thực tế — 02/12/2026

- Full suite `acceptance_03/full_tests.xml`: **301 passed,0 failed/error/skip**,3 warnings V1;275,80giây cho subprocess (pytest báo273,03giây). Bao gồm227tests cũ,15tests Graduation và59tests audit remediation; không xóa hoặc đổi tests cũ để đạt số này.
- Sau bước cuối chỉ Việt hóa legend biểu đồ, chạy lại toàn bộ15tests Graduation: **15passed**,0failure/skip,26,64giây. Full301 không được mô tả là lần chạy mới sau bước sửa nhãn này; logic/query/export không thay đổi ở bước đó.
- HTTP realserver: cả6trang `ready`, không error/exception; tải CSV đơn HTTP200. `final_verification.json` đối chiếu599rows và quantity đúng PurchaseOrders/template thực, không chèn cặp giả hay thay số lượng cho các SKU đang ẩn.
- Chrome headless `visual_localized/checks.json`:6trang×2viewports (1440×900 và390×844),12captures,0JS exception,0horizontal page overflow; xác nhận Plotly SVG đã render, không chỉ footer đã xuất hiện. Đã xem ảnh desktop cả6trang và overview mobile; sau Việt hóa đã xem lại overview/inventory desktop và overview mobile. Đường dẫn/ghi chú cụ thể trong `visual_review.md`.
- Hash536tệp gốc thuộc reference/models/results/database/src/configs/scripts trước/sau: **0thayđổi**, gồm database gốc và sidecars. `frozen_before.json` và `final_verification.json` chứa bằng chứng. Các assets nghiên cứu khác không nằm trong diff; không chạy pipeline huấn luyện/tối ưu/Official decision mới.
- Entry Enterprise,12views,services/components/styles cũ và tests cũ vẫn nguyên; Git diff mới chủ yếu entry/six wrappers/shared view/service wrapper/new tests/QA script/docs.

Lỗi phát triển được giữ: `development.xml` có7failures (pie không tương thích helper chung và thiếu tham số title của table), đã sửa ở presentation layer mới; `development_02.xml`11pass. `acceptance/` cófull299pass nhưng HTTP script trỏ sai default route; `acceptance_02/` cófull301 và HTTP/browser cơ bản nhưng CLIexit1 khi in Unicode dưới cp1252 sau khi ghi summary. Hai packet đó không là nghiệm thu cuối, dù summary nội bộ có thể báo checks_passed. `acceptance_03` sửa route và output encoding, CLIexit0. Ảnh chụp quá sớm trong các packet đầu chưa có chart; `visual_final`/`visual_localized` bổ sung chờ Plotly SVG, đã xem lại ảnh thực; không lấy DOMfooter làm chứng cứ biểu đồ đã vẽ.

Chạy lại QA (thư mục chưa tồn tại):

```powershell
.venv/Scripts/python.exe -X utf8 scripts/verify_graduation_edition.py --output-dir reports/graduation_edition/20261202_graduation/acceptance_04
```

Script cần frozen_before.json ở thư mục cha theo packet hiện tại; khi tự tạo run khác hãy dùng output-dir mới bên dưới `reports/graduation_edition/20261202_graduation/` để giữ đúng baseline, ví dụ `.../acceptance_04`. Các server/Chrome kiểm thử đã được dừng; lệnh Streamlit đầu tài liệu là lệnh chạy sử dụng thông thường.
