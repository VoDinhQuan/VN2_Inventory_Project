# Kế hoạch chốt Graduation Release — 04/12/2026

Baseline `b3712b1c`, nhánh `ui/antigravity-final-redesign`. Chỉ chốt bàn giao; không phát triển tính năng, redesign, train, replay Official Test, sửa nghiên cứu hoặc đóng findings.

1. Xác minh Git, tài liệu và bằng chứng cũ; rà đường dẫn thiết kế, frozen manifest, launcher, dependencies và quyền phân phối.
2. Lập inventory file/byte/SHA-256 và các profile bàn giao offline. Giữ nguyên mọi tài sản nghiên cứu, evidence cũ và đường dẫn checksum. Không đóng gói tài liệu/dữ liệu bên thứ ba khi chưa có căn cứ quyền phân phối.
3. Chạy kiểm tra chỉ đọc database/tài sản; kiểm trình duyệt thực sáu trang, filter/reset, H1–H3, 5/16 cấu hình, trace và CSV599. Đối chiếu XML và source snapshot của 336 tests đã chạy; giữ rõ root suite chưa đạt. Không chạy lại các thí nghiệm nghiên cứu.
4. Tạo manual/demo/checklist, sáu ảnh hiện hành, sơ đồ chỉnh sửa được và phiên bản tài liệu báo cáo cập nhật riêng. Cập nhật README/HANDOVER/PROJECT_STATUS/CHANGELOG; đối chiếu SHA sau cùng.

Tiêu chí nghiệm thu: đúng baseline và phạm vi; không đổi research/UI code; mọi dữ liệu định lượng có nguồn; DB integrity/FK và SHA đạt; sáu trang/CSV chạy thật; hồ sơ phân biệt snapshot PASS với root FAIL và quyền phân phối chưa xác minh. Báo cáo trung thực mọi kiểm tra không thực hiện được. Không push/merge.

Output mới chỉ ghi trong run này và `reports/thesis_release/20261204/`; không ghi đè evidence tiếp quản Antigravity. Các tài liệu root được bổ sung phần release, giữ lịch sử.
