# Rà soát ảnh thật — 03/12/2026

Đã mở xem nội dung sáu trang ở 1280 và 1440 px, gồm ảnh gốc và crop phục vụ đọc chi tiết. Ảnh gốc không bị sửa. `visual_review/` chứa crop chẩn đoán; không dùng chúng để thay screenshot gốc. Các ảnh nghiệm thu dưới đây dùng source bố cục cuối.

| Trang | Trước, 1280 px | Sau, 1280 px | Sau, 1440 px | Nhận xét |
|---|---|---|---|---|
| Tổng quan | [Ảnh](screenshots/before/overview_1280.png) | [Ảnh](screenshots/verified_desktop/overview_1280.png) | [Ảnh](screenshots/verified_desktop/overview_1440.png) | KPI và tiết kiệm theo cấu hình đang xem; khác Benchmark trước đây là thay phạm vi trình bày, không sửa kết quả |
| Dữ liệu | [Ảnh](screenshots/before/analysis_1280.png) | [Ảnh](screenshots/verified_desktop/analysis_1280.png) | [Ảnh](screenshots/verified_desktop/analysis_1440.png) | Tổng lượng bán và danh mục nổi bật, nhiều chỉ số được chia hai hàng |
| Dự báo | [Ảnh](screenshots/before/forecast_1280.png) | [Ảnh](screenshots/verified_desktop/forecast_1280.png) | [Ảnh](screenshots/verified_desktop/forecast_1440.png) | Bộ chọn hai hàng, ba horizon rõ, màu actual/forecast nhất quán |
| So sánh | [Ảnh](screenshots/before/compare_1280.png) | [Ảnh](screenshots/verified_desktop/compare_1280.png) | [Ảnh](screenshots/verified_desktop/compare_1440.png) | Bảng ở gần đầu trang hơn; tốt nhất từng cột thuộc các cấu hình khác nhau |
| Tồn kho | [Ảnh](screenshots/before/inventory_1280.png) | [Ảnh](screenshots/verified_desktop/inventory_1280.png) | [Ảnh](screenshots/verified_desktop/inventory_1440.png) | Model/snapshot cùng hàng; chi phí thành phần và service của snapshot có nhãn rõ |
| Đặt hàng | [Ảnh](screenshots/before/orders_1280.png) | [Ảnh](screenshots/verified_desktop/orders_1280.png) | [Ảnh](screenshots/verified_desktop/orders_1440.png) | Bộ lọc Orders > 0, bảng trạng thái và giải thích từng dòng; bảng rộng cuộn nội bộ |

[Ảnh sau khi click dòng thứ hai](screenshots/sidebar_acceptance/order_selected.png) cho thấy giải thích cửa hàng 0 / sản phẩm 182. [JSON điều hướng sidebar thực](screenshots/sidebar_acceptance/checks.json) xác nhận 12 lượt desktop; [JSON năm viewport](screenshots/final/checks.json) ghi cả 1920/tablet/mobile.

Các lượt cũ được giữ để truy xuất. Không dùng ảnh đen từ thử nghiệm `screenshots/acceptance/` hoặc ảnh dialog probe deep-link trong `filter_diagnostic/` làm ảnh giao diện đã nghiệm thu. Giới hạn của probe được ghi trong [QA_REPORT.md](QA_REPORT.md). Không tuyên bố pixel-perfect hoặc accessibility toàn diện.
