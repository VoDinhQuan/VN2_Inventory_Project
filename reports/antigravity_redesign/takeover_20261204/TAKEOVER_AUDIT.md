# Kiểm tra tiếp quản Antigravity — 04/12/2026

Nguồn bắt đầu `0a0e51ff` trên `ui/antigravity-final-redesign`, cha `52bd176d` trên `ui/retail-redesign-20261204`. Workspace sạch trước tiếp quản; không reset/revert/merge. Đọc AGENTS, README, PROJECT_STATUS, sáu source/assets được Antigravity sửa, HTML, ảnh và logs trong các thư mục trước/after_v1/prototype.

## Hiện trạng độc lập

| Phần | Đã có bằng chứng | Phần chưa được chứng minh lúc tiếp quản |
|---|---|---|
| Shell/thiết kế | Menu ba nhóm/sáu trang, header, filter ngang có model, logo, cards/Plotly/insights, source reuse | Header CSS ghi 60px nhưng DOM đo 30,59px; chưa kiểm thao tác cuối với filter/state/export |
| Dữ liệu/logic | Các views gọi lại SQLite/services, 5 đại diện/16 configs, trace/export cũ được giữ | Nhãn scope/date còn tĩnh; chưa thấy nghiệm thu root manifest sau khi thêm reference/ui |
| Sáu trang | 43 ảnh Antigravity và source đã thực hiện, chụp lại bằng Playwright trước sửa | Không có XML pytest hay báo cáo nghiệm thu mới trong thư mục bàn giao; ảnh không chứng minh mọi nút |
| Kiểm thử ban đầu mới | 39/39 UI tests đạt 39,62 giây, sáu trang 1440 chạy lại và render prototype | Full suite/integrity, export bytes, đối soát số và browser đa kích thước cần chạy tiếp |

Giữ những phần đã hoạt động. Source `graduation_app.py`, logo và cấu trúc sáu trang của Antigravity không bị viết lại; các sửa tập trung ở component, presentation helper, views và CSS.

## Findings và cách xử lý

| ID | Mức | Bằng chứng | Xử lý / trạng thái |
|---|---|---|---|
| UI-T01 | Low | Log after_v1 có cảnh báo alt trống tại chart overview; title rỗng là chủ ý vì dùng header ngoài | Thêm alt mô tả riêng/fallback từ traces, giữ header; regression kiểm chart thật và log |
| UI-T02 | Medium | Nhãn “Tất cả chuỗi” và ngày cố định khi chọn Store/Product/date; orders/inventory cũng dùng nhãn score thay cho phạm vi đang xem | Count cặp thật và range lấy từ rows theo loại trang; tách historical/score/target/simulation/decision |
| UI-T03 | Low | DOM topbar 1440: cao 30,59px, thiếu bề ngang dù CSS mô tả 60px | Native height + min-height/width theo key; kiểm lại hình học ở desktop |
| UI-T04 | Medium | Pandas sum bỏ NaN, nên actual ba tuần thiếu một phần có thể hiển thị tổng 0 | Require đủ ba actual để tổng hợp; thiếu → —, không impute. Test thay actual trong fixture UI, không sửa dataset |
| UI-T05 | Low | Trace có projected_before_receipt/projected_lead_lost nhưng phần giải thích không còn hiển thị; cảnh báo policy attribution bị rút gọn | Phục hồi các giá trị/ý nghĩa từ trace và chú thích mô hình+policy, không tính lại quyết định |
| UI-T06 | Low | Metric panel forecast ba cột cố định; reset select None hiện placeholder tiếng Anh; ghi chú sidebar thiếu tương phản | Grid native tự wrap, placeholder Tất cả, màu ghi chú sáng hơn; giữ native metric/table và hợp đồng keys |
| UI-T07 | Low | Native browser reset/date editing tạo warning do vừa truyền default vừa set Session State | Khởi tạo state một lần, để DateInput nhận range từ state; test reset/incomplete date và kiểm log |
| UI-T08 | Medium (compatibility) | Root full suite: 333 pass, 2 fail, 1 error; verify_frozen từ chối 20 references thay vì 18 do thêm đúng HTML/PNG UI | Giữ guard/source/manifest nguyên vẹn. Bổ sung profile snapshot QA có đúng 18 research files, test live UI/20-file tree riêng; root guard vẫn từ chối theo thiết kế, công khai giới hạn |

Các finding này thuộc lượt UI, không đóng hoặc thay severity/containment của 19 findings nghiên cứu gốc. Không đổi model, phương pháp đánh giá hoặc tối ưu lại bằng Official Test.

## Bảo toàn

Đối chiếu trực tiếp 2.113 hashes từ baseline retail cũ và 186 hashes Antigravity đều đúng (`historical_baselines.json`), trước khi dựa vào snapshot mới. Snapshot tiếp quản bảo vệ 2.437 file, gồm reference/ui, reference VN2, database/models/results/src/configs, thesis và evidence cũ. Source Antigravity trước sửa có inventory/hash riêng; Git giữ commit WIP để đối chiếu từng thay đổi.

`reference/ui/VN2_Intelligence_Preview (1).html` chỉ dùng bố cục. Các số/đường minh họa trong HTML không được nạp vào ứng dụng hoặc trình bày như kết quả thực nghiệm. Runtime của các lượt chụp dưới tải QA đồng thời không dùng để kết luận tăng tốc.
