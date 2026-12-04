# Sơ đồ cho bản báo cáo release

1. **Hình R.7. Kiến trúc phần mềm chốt** — `architecture.mmd`; đối chiếu entry, views và services. Nhánh inference nâng cao/What-if được phân biệt với luồng xem forecasts đã lưu.
2. **Hình R.8. ERD hiện hành** — `erd.mmd`, bản sao byte-exact từ `docs/diagrams/erd.mmd`; physical schema giữ tại `database/schema.sql`, gồm composite keys và provenance đầy đủ. Không coi diagram giản lược thay DDL.
3. **Hình R.9. Luồng xem dự báo** — `forecast_flow.mmd`; chọn lọc không huấn luyện.
4. **Hình R.10. Luồng giải thích và xuất đơn** — `order_flow.mmd`; as-of, pipeline, lost sales, đối chiếu orders và full template.

Nguồn: source ứng dụng baseline `b3712b1c` và database/schema đã đối chiếu SHA. Mermaid có thể chỉnh sửa và render bằng công cụ hỗ trợ; không tải database/source lên dịch vụ vẽ trực tuyến. Các `.mmd` mới sẽ được parse thử bằng Mermaid; bản ảnh giao diện trong `../figures/` là Playwright thật, không phải các sơ đồ này.
