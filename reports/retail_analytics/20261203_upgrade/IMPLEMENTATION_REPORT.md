# VN2 Intelligence — Báo cáo nâng cấp Retail Analytics 1.1

Ngày 03/12/2026. Base `376bc6d3`, nhánh riêng `ui/retail-analytics-upgrade`, workspace sạch khi bắt đầu. Phạm vi là giao diện và truy vấn trình bày trên tài sản nghiên cứu có sẵn; không huấn luyện, chỉnh policy/simulator, thay database hoặc thực hiện Phase 14–18.

## Trước và sau

| Thành phần | Bản trước | Bản 1.1 |
|---|---|---|
| Sidebar | Nhãn Professional Graduation và thông tin lặp | Sáu mục native có icon/active/hover, phiên bản gọn và hướng dẫn hiện hành; giữ thu gọn native |
| Tổng quan | KPI đối chứng cố định, scatter năm đại diện | Chọn cấu hình để xem KPI; tiết kiệm so EXP01, hai biểu đồ đối chiếu chi phí/phục vụ và tuần chi phí cao nhất |
| Dữ liệu | Thống kê zero, xu hướng và top cửa hàng | Thêm tổng lượng bán và top sản phẩm; bar ngang, phân bố mở khi cần, bảng tối đa 600 dòng/CSV đầy đủ |
| Dự báo | Bốn bộ chọn xếp dọc, actual màu xanh lá | Bộ chọn hai hàng, actual navy và forecast xanh dương; metric có tooltip và phạm vi riêng |
| So sánh | Năm đại diện và đủ 16 cấu hình | Highlight min/max riêng từng tiêu chí; phân biệt mô hình và tổ hợp policy; runtime replay có nguồn/giới hạn |
| Tồn kho | On-hand/pipeline/lost/cost, đồ thị dòng hàng | Thêm holding/shortage/fill/số cặp thiếu, chi phí tuần và top sản phẩm chi phí; so sánh tổ hợp ở mục mở rộng |
| Đặt hàng | Tìm mã, chọn dòng, giải thích và CSV | Thêm lọc chỉ Orders > 0; bảng rỗng do tìm kiếm vẫn cho tải đủ template; giữ trace/công thức đã kiểm chứng |

## Kiến trúc và file thay đổi

Luồng dữ liệu giữ nguyên: SQLite/artifacts → services chỉ đọc → trang nghiệp vụ → components. Không đưa huấn luyện hoặc optimization vào giao diện. Query cache hiện có được tái sử dụng; runtime và biểu đồ phân bố chỉ tải khi mở phần nâng cao. Không thêm dependency.

| File | Vai trò thay đổi |
|---|---|
| `dashboard/graduation_app.py` | Tiêu đề, sidebar gọn, hướng dẫn bản 1.1 |
| `dashboard/graduation/views.py` | Sáu trang, phạm vi KPI, đối chiếu Benchmark, top sản phẩm, snapshot và bộ lọc đơn |
| `dashboard/graduation/professional.py` | CSS dùng chung, trạng thái thiếu đã xảy ra màu đỏ, định dạng và hover |
| `dashboard/services/professional.py` | So sánh đối chứng, ranking lịch sử, lọc bảng đơn và aggregate runtime từ artifact |
| `dashboard/components/tables.py` | Highlight theo từng cột, định dạng forecast/sai số/runtime; mặc định Enterprise giữ nguyên |
| `.streamlit/config.toml` | Nền canvas #F8FAFC, dùng theme native hiện có |
| `run_dashboard.bat` | Tên cửa sổ gọn; entry/venv/local binding giữ nguyên |
| `tests/test_retail_analytics.py` | Tính tay, SQL độc lập và AppTest thao tác thật |
| `scripts/smoke_retail_analytics.py` | HTTP navigation/filter/empty state/export |
| `scripts/check_retail_analytics.py` | Chrome, viewport, DOM/render, screenshot và chọn dòng thực |
| `scripts/verify_retail_analytics_data.py` | So checksum, metrics với SQL/NumPy và CSV với PurchaseOrders |
| `docs/RETAIL_ANALYTICS_GUIDE.md` | Hướng dẫn chạy, từng trang và demo |
| `docs/RETAIL_ANALYTICS_UPGRADE_PLAN.md` | Kế hoạch/tiêu chí nghiệm thu trước sửa |
| README, PROJECT_STATUS, CHANGELOG và hai tài liệu UI | Chỉ dẫn hiện hành; giữ nội dung lịch sử |

Danh sách Git đầy đủ và checksum bàn giao nằm trong manifest cùng thư mục. Báo cáo/screenshots cũ ở `reports/graduation_ui/` giữ nguyên byte.

## Tính trung thực và phạm vi

Chi phí/fill rate dùng so sánh đều giao tuần 3–8 và cùng bộ lọc SKU. Snapshot thuộc một tuần; top chi phí/đồ thị thuộc khoảng thời gian đã ghi, có thể gồm khởi tạo 1–2. Analysis chỉ lịch sử, không dùng Official Test để chọn mô hình. Actual hậu kiểm được hiển thị, không đi vào quyết định quá khứ. CSV vẫn xuất toàn bộ cặp thực tế; bộ lọc Orders > 0 chỉ tác động bảng xem.

Không gắn nhãn “Phương pháp đề xuất” dựa trên thứ hạng test. Cấu hình trong Tổng quan là cấu hình người xem chọn để đối chiếu. Tiết kiệm âm nghĩa là chi phí cao hơn; fill rate có thể thấp hơn khi cost thấp hơn. Runtime là replay toàn danh mục với cache/thứ tự dùng chung, không phải latency độc lập. Không gọi trạng thái đáp ứng trong tuần là xác suất tồn kho phù hợp; không gán tồn cao khi thiếu ngưỡng.

## Chức năng giữ lại và nội dung được gọn lại

Giữ sáu trang, ba bộ lọc/reset, năm cấu hình đại diện và tab đủ 16, forecast H1–H3, bảng/CSV, giải thích dòng đặt hàng, công thức từng policy, importance/SHAP đã lưu, phân nhóm/checksum và What-if lịch sử. Enterprise `dashboard/app.py` cùng 12 trang vẫn còn. Không xóa bài test cũ.

Bỏ nhãn edition trang trí, nút tải lịch sử trùng chức năng CSV của bảng và đồ thị zero mặc định trùng phần thống kê; giữ thông tin zero trong KPI và toàn phân bố ở mục mở rộng. Nhận xét So sánh chuyển xuống sau kết quả. Dự báo/Tồn kho gộp bộ chọn để giảm chiều cao.

## Kiểm chứng, ảnh và giới hạn

Kết quả thực thi, lỗi của harness trung gian, ảnh được duyệt và giới hạn nằm trong [QA_REPORT.md](QA_REPORT.md). Ảnh baseline ở `screenshots/before/`; các lượt chụp sau được giữ theo thư mục riêng, không ghi đè.

Giữ sidebar native khoảng 256 px, người dùng có thể thu gọn/đổi kích thước; không ép 220–240 px bằng selector nội bộ dễ hỏng. Font ưu tiên Inter/Segoe UI fallback, không tải font ngoài. Bảng dùng định dạng số theo API native, KPI/Plotly dùng dấu phân cách tiếng Việt. Chưa chứng nhận cài sạch, bảo mật production, accessibility toàn diện hoặc khả năng bảo vệ của sinh viên khi chưa diễn tập.

Không công bố phần trăm tăng tốc: các lượt chụp có điều kiện chờ render khác nhau và một số lượt chạy cùng kiểm thử. Số giây trong JSON chỉ mô tả lượt đó.

## Chạy và đối chiếu

Chạy `run_dashboard.bat` hoặc `.venv/Scripts/python.exe -m streamlit run dashboard/graduation_app.py --server.address=127.0.0.1`. Hướng dẫn từng trang: [Retail Analytics Guide](../../../docs/RETAIL_ANALYTICS_GUIDE.md). Bản trước ở commit `376bc6d3`; không cần khôi phục model/database để xem Enterprise. Không merge main hoặc push trong nhiệm vụ này.
