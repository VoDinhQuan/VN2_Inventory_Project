# Hồ sơ báo cáo Graduation Release — hoàn tất 05/12/2026

Run bắt đầu 04/12, hoàn tất sau thời điểm sang ngày; đường dẫn phiên bản `20261204` giữ nguyên. Bản riêng này cập nhật tài liệu hiện hành, không ghi đè bất cứ file nào trong `reports/thesis/` hoặc `reports/graduation_final/`.

- [Bản thảo gộp cập nhật](GRADUATION_REPORT_RELEASE.md): giữ bảy chương của bản gọn, cập nhật phần QA/UI và thêm sáu ảnh thực. Lịch sử kiểm chứng 165 bundles/inference/parity của bản gọn được ghi là bằng chứng trước release, không nói đã chạy mới.
- [Tổng hợp kết quả có nguồn](EXPERIMENT_SUMMARY.md): năm đại diện, toàn bộ 16 cấu hình, scope MAE pooled/score-window, gồm các kết quả bất lợi; CSV ở `tables/`.
- [Source ledger](source_ledger.json): SHA nguồn/bảng mới; 55 bindings gốc của bản gọn được giữ tại run render_02. Kiểm đối chiếu mới: `reports/final_release/20261204_b3712b1c/experiment_reconciliation.json`.
- [Ảnh sáu trang](figures/) và [sơ đồ kiến trúc, ERD, forecast, order](diagrams/README.md): Mermaid đã parse và render local; có `.svg` và `.png` xuất kèm.
- [Manual hiện hành](../../../docs/release/USER_MANUAL.md), [bàn giao offline](../../../docs/release/OFFLINE_HANDOVER.md), [demo/checklist](../../../docs/release/DEMO_AND_ACCEPTANCE.md), [test profiles](../../../docs/release/TEST_PROFILES.md).

Tên đề tài và kết quả khoa học không thay đổi. APA7 vẫn là lựa chọn tạm thời, chưa áp mẫu trường hoặc duyệt GVHD. Giữ 19 findings theo hồ sơ kiểm toán; không coi acceptance UI là đóng findings hoặc chứng nhận đủ điều kiện bảo vệ. Cần dàn trang, thông tin hành chính, kiểm nguồn/bản quyền và diễn tập trước nộp.
