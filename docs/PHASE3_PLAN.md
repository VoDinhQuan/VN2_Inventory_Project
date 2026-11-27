# Phase 3 — Kế hoạch và nghiệm thu

1. Đọc AGENTS/status/Data Dictionary và manifest Data Audit; kiểm tra hash historical_long.parquet trước đọc, xác nhận 599×157, split historical và cutoff08/04/2024. Không nạp Official Test hay kết quả chi tiết benchmark.
2. EDA mô tả sales gốc: phân phối, tổng tuần/cửa hàng/sản phẩm/hierarchy, top/bottom, zero/stockout/missing, trend/seasonality/ACF, gián đoạn/outlier. Không điền thiếu hoặc xóa outlier; tách nhận xét khỏi kết luận nhân quả.
3. Segmentation với công thức/ngưỡng công khai và edge cases: ADI/CV² của lượng dương, Smooth/Erratic/Intermittent/Lumpy; XYZ theo CV toàn sales; ABC theo sản lượng (không có giá). Thống kê toàn157tuần gắn nhãn descriptive_only.
4. API modeling bắt buộc fit dữ liệu≤training_end của mỗi fold, lưu cutoff; transform chỉ gắn nhãn đã fit cho khóa, không tính lại bằng validation/test. Test perturb tương lai không đổi kết quả fit, xử lý zero/one event/missing/ranh giới/tie đúng kỳ vọng tính tay.
5. Xuất bảng CSV, figures PNG/SVG với tiêu đề/đơn vị/chú thích/nhận xét tiếng Việt, report tự sinh từ bảng thực tế và figure catalog. Tạo và chạy hai notebook, chạy tests phù hợp và toàn bộ suite; ghi provenance/status/changelog, dừng trước Phase4.

Nghiệm thu: lịch sử đúng manifest, không đọc test trong EDA/segmentation, đủ nhóm phân tích, tổng nhóm nhất quán với tổng lịch sử. Không suy diễn số phân nhóm trước khi tính; tổng nhãn và undefined phải bảo toàn599cặp. Mọi con số trong báo cáo truy về CSV/JSON; mọi biểu đồ có nhận xét định lượng và hàm ý dự báo/tồn kho bằng tiếng Việt. Không khẳng định phân nhóm cải thiện mô hình khi chưa backtest.
