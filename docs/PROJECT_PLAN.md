# Kế hoạch dự án

Ngày lập và cập nhật: 27/11/2026. Phase 0–3 đã hoàn thành; hiện dừng trước Phase 4. Kiến trúc data layer thực tế dùng src/config.py, src/data_loader.py và src/data_audit.py. Simulator/state/policy interface/official adapter/submission exporter đã triển khai và qua full parity; benchmark nguyên bản khớp công bố. EDA và segmentation đã triển khai trong src/eda.py, src/segmentation.py, notebooks02/03 và reports/eda/. Xem PROJECT_STATUS.md, docs/DATA_QUALITY_REPORT.md, docs/INVENTORY_SIMULATION.md, docs/EDA_REPORT.md. Các mô hình/chính sách đề xuất, preprocessing/features và dashboard vẫn là kế hoạch.

Đề tài: Ứng dụng học máy trong dự báo nhu cầu và tối ưu hóa chính sách hàng tồn kho ngành bán lẻ: nghiên cứu thực nghiệm trên bộ dữ liệu VN2.

## Kiến trúc dự kiến

Sơ đồ dưới là kiến trúc tổng thể mục tiêu. Data layer và simulation layer đã triển khai qua Phase 2 bằng các module nêu trên; các layer còn lại chưa triển khai.

`reference/ → data/raw/ → src/data → src/features → src/forecasting → src/policies → src/simulation → src/evaluation → results/, reports/ → dashboard/`

Các mô-đun sử dụng cấu hình trong configs/, mô hình trong models/, kiểm thử trong tests/, script điều phối trong scripts/. Dashboard chỉ đọc kết quả có provenance và gọi dịch vụ nghiệp vụ, không chứa thuật toán huấn luyện. notebooks/ phục vụ phân tích, không thay thế pipeline. Chưa tạo hàng loạt thư mục rỗng.

Nguồn gốc dữ liệu: SHA-256 + đường dẫn + phiên bản cấu hình + seed + thời điểm chạy + Git revision khi đã có commit. Raw là bản sao kiểm chứng checksum, không sửa bản gốc. Đầu ra mỗi run tách biệt, có manifest và nhật ký. Database dự kiến SQLite cho metadata/run/forecast/state/order/metric ở Phase 9; chưa tạo database và chưa quyết định schema cuối.

## Lộ trình và đầu ra

| Phase | Phạm vi | Đầu ra/điều kiện qua cổng |
|---|---|---|
| 0 | Audit workspace, môi trường, nguồn, kế hoạch | Hồ sơ hiện tại và kiểm tra cấu trúc đạt |
| 1 | Data loader/audit | Dictionary, missing/duplicate/negative/zero, kiểu dữ liệu, lịch tuần, đối chiếu các snapshot, test loader |
| 2 | Benchmark và simulator | Tái lập riêng 913,8 / 4.334,0 EUR; parity từng tuần/SKU cùng đơn |
| 3 | EDA/segmentation | Trend, seasonality, ACF, ADI/CV², XYZ; ABC sản lượng nếu không có giá |
| 4 | Stockout/features | Raw/mask/ước lượng lịch sử; unit test chống leakage |
| 5 | Baseline/backtest | Naive, MA, seasonal naive, SBA; dự báo H1–H3 cùng fold |
| 6 | Global ML | LightGBM, CatBoost direct H1–H3; tìm tham số trên validation |
| 7 | Policy | Fixed WOS, order-up-to, safety stock, projected, quantile; chọn bằng chi phí validation |
| 8 | Thực nghiệm cuối | Ablation/sensitivity, khóa cấu hình, final test, mọi lần đánh giá được ghi nhận |
| 9 | Database/kiến trúc | Schema, sơ đồ phản ánh triển khai thật và kiểm tra tích hợp |
| 10 | Streamlit tiếng Việt | 14 chức năng đã yêu cầu, bộ lọc và giải thích đề xuất, dữ liệu pipeline thật |
| 11 | QA/tái lập | Test tích hợp, app smoke, hướng dẫn tái chạy sạch |
| 12 | Báo cáo/bảo vệ | Luận văn, model card, tài liệu sử dụng, câu hỏi bảo vệ |

Không cam kết mô hình vượt benchmark. Ưu tiên đúng mô phỏng và tránh leakage trước khi tăng độ phức tạp. Chưa ước lượng thời gian đào tạo vì chưa đo runtime. Mỗi phase cần báo cáo và cập nhật trạng thái; Phase 4 chỉ bắt đầu khi người dùng yêu cầu.
