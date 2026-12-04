# VN2 Intelligence — hướng dẫn sau tiếp quản Antigravity

Ứng dụng chính vẫn là `dashboard/graduation_app.py`; mở `run_dashboard.bat` hoặc:

```powershell
.venv/Scripts/python.exe -m streamlit run dashboard/graduation_app.py --server.address=127.0.0.1
```

Giữ sáu trang và thiết kế Antigravity. Mô hình/chính sách nằm cùng hàng với cửa hàng, sản phẩm, khoảng ngày và nút Đặt lại. Trang dữ liệu dùng lịch sử; trang so sánh dùng các cấu hình đã lưu. Đổi trang giữ bộ lọc chung, còn mô hình/origin/snapshot là lựa chọn riêng từng trang.

Nhấn Đặt lại đưa cửa hàng/sản phẩm về Tất cả và ngày về phạm vi đầy đủ. Ô chưa chọn có placeholder Tất cả, tương ứng không hạn chế danh mục. Ngày là các đoạn ngày/tháng/năm có thể sửa bằng bàn phím, cần rời trường ngày để áp dụng; cũng có thể chọn bằng lịch. Chỉ chọn một đầu khoảng sẽ có hướng dẫn chọn đủ ngày.

## Dùng sáu trang

1. **Tổng quan**: bốn KPI từ phạm vi thực, chi phí tuần/cơ cấu và actual–forecast một horizon. H3 mặc định có đủ tuần chấm điểm; H1/H2 không được nối thêm dự báo. Nhận định báo cả tiết kiệm và thay đổi fill rate.
2. **Phân tích dữ liệu**: chỉ lịch sử, bốn KPI chính và thông tin số tuần/zero/stockout, xu hướng, top sản phẩm/cửa hàng, bảng tìm kiếm và CSV. Dải nguồn phản ánh khoảng ngày thực sự khớp bộ lọc. In Stock=False không xác định lượng cầu mất.
3. **Dự báo**: chọn mô hình ở thanh trên, sau đó cặp thực tế, origin và lookback. H1–H3 và tổng ba tuần lấy từ forecasts đã lưu. Metric bên phải tự xuống dòng khi chật. Actual thiếu hiển thị chưa xác định, không cộng thành 0.
4. **So sánh**: đọc cost–service riêng, sai số/chi phí/fill rate của năm đại diện và đầy đủ 16 cấu hình; sắp xếp/tải bảng, mở runtime/SHAP khi cần. Không chọn lại mô hình bằng test.
5. **Tồn kho**: chọn snapshot; phân biệt KPI một tuần với đồ thị của toàn khoảng. Có thể gồm khởi tạo tuần 1–2; phần so sánh chỉ tuần 3–8. Forecast trống khác dự báo 0. Các cấu hình khác cả mô hình và chính sách, không suy ra tác động thuần của policy.
6. **Đặt hàng**: chọn tuần, tìm kiếm hoặc chỉ cặp cần đặt, click dòng để xem tồn/pipeline/mục tiêu và lượng đặt, gồm tồn dự kiến trước nhận hàng và thiếu ước tính trong lead time. Giữ công thức và trace đối soát. CSV VN2 luôn đầy đủ template, ngay cả khi bảng lọc rỗng; không gửi đơn cho nhà cung cấp.

Nguồn là doanh số quan sát VN2 và tồn kho mô phỏng lịch sử, không phải kho doanh nghiệp trực tuyến. Không có train hoặc lựa chọn mô hình mới khi đổi bộ lọc. Các mục nâng cao và What-if lịch sử được giữ nguyên.

## Kiểm thử có thể chạy lại

Playwright là dependency QA tùy chọn, tách khỏi runtime:

```powershell
.venv/Scripts/python.exe -m pip install -r requirements-browser-qa.txt
.venv/Scripts/python.exe -X utf8 scripts/check_antigravity_takeover.py --output reports/antigravity_redesign/MOT_RUN_MOI --widths 1280 1440 1920 --interactions --prototype
```

Harness dùng Chrome được cài trên máy và profile riêng, khởi động/dừng server local do nó sở hữu, lưu ảnh/trace và các CSV tải thật. Không đóng trình duyệt của người dùng. Cần chọn output chưa tồn tại; không ghi lại run cũ.

## Phân biệt UI references và frozen research

Antigravity thêm hai thiết kế dưới `reference/ui/`. Guard V1 kiểm toàn cây `reference/` và cố ý từ chối cây có 20 file thay vì 18 đã khóa. Vì vậy full pytest trực tiếp tại root hiện có thể báo lỗi reference/import; không sửa source frozen, manifest, dữ liệu hoặc tests để bỏ qua guard.

Chạy kiểm thử legacy trong bản sao độc lập có đúng inventory nghiên cứu, trong khi kiểm browser trực tiếp trên ứng dụng và database hiện hành:

```powershell
.venv/Scripts/python.exe -X utf8 scripts/run_ui_acceptance.py --baseline reports/antigravity_redesign/takeover_20261204/protected_before.json --output reports/antigravity_redesign/MOT_RUN_TEST_MOI
```

Runner xác minh mọi hash của 18 references và chỉ cho phép đúng hai design paths đã khai báo làm additions. Copy file byte-exact, gồm source/tests hiện tại và DB/models/results, vào workspace QA riêng; không hardlink, không sửa guard/checksum và không chạy lại Official Test. Source phải được giữ ổn định khi chạy. Log/XML/execution ở output; thư mục `workspace/` lớn có thể giữ để kiểm tra lại, không đưa vào Git.

Đây là hai profile kiểm chứng khác nhau. Không trình bày kết quả trong snapshot như full suite trực tiếp tại root đã đạt. Lỗi guard của profile root và nguyên nhân được lưu nguyên trạng trong báo cáo QA. Người dùng dashboard chỉ cần bộ SQLite/artifacts hiện có; không cần chạy import/train/replay để demo.

Đọc `HANDOVER.md` trước khi AI khác tiếp tục. Bằng chứng tiếp quản lưu dưới `reports/antigravity_redesign/takeover_20261204/`; các ảnh/log/baseline Antigravity cũ giữ nguyên. Cài sạch, accessibility toàn diện, bảo mật public và readiness bảo vệ tổng thể cần kiểm riêng; demo ưu tiên URL gốc và sidebar.
