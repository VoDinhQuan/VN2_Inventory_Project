# Giới hạn được ghi nhận — Phase 11

Ngày 28/11/2026. Phân biệt lỗi đã sửa ở boundary/UI với hành vi legacy vẫn lưu để giữ nguyên source/model đóng băng. Chi tiết severity và bằng chứng: `reports/qa/CODE_REVIEW.md`.

| Phạm vi | Giới hạn còn lại / cách sử dụng đúng |
|---|---|
| Frozen training v1 | Seed, threads, trees, early stopping và một số origin settings không hoàn toàn điều khiển qua YAML. Guard QA/sandbox từ chối cấu hình lệch canonical; chạy trực tiếp script legacy vẫn có rủi ro. Cần phiên bản mới để tổng quát hóa. |
| Missing observations | Feature panel v1 không giữ ADI unknown khi raw history thiếu. Dataset hiện tại đầy đủ nên không ảnh hưởng kết quả công bố. `src/feature_panel_v2.py` sửa riêng có kiểm thử; chưa thay vào frozen models/runner. Không triển khai v1 cho nguồn mới có missing mà không xử lý contract. |
| All-zero training portfolio | Baselines hỗ trợ lịch sử toàn zero; CatBoost native từ chối khi toàn bộ target của global training pool giống nhau. Một chuỗi zero trong pool nhiều chuỗi không đồng nghĩa tình huống này. Chưa có fallback constant-model đã chọn/kiểm chứng theo protocol. |
| Legacy import | Chốt journal/value reconciliation mới nằm ở `scripts/import_results.py` → `validated_import`. Gọi trực tiếp importer v1 có thể bỏ qua bảo vệ; v1 không còn là entry point khuyến nghị. Direct SQL có thể bypass scientific gate. |
| Explainability | Importance/SHAP đang lưu thuộc rolling OOF H1, không phải final weights hoặc lời giải thích local cho mọi SKU. UI đã ghi ngày fit/sample/version. SHAP không chứng minh quan hệ nhân quả. |
| Secondary metrics | `stockout_rate` trong kết quả cũ là tỷ lệ SKU–tuần có Missed Sales>0; không đồng nhất cờ In Stock=False hoặc End Inventory=0. Chưa đổi tên cột frozen; cần đọc đúng định nghĩa. |
| Tính độc lập khoa học | Official benchmark/parity đã lộ chi tiết test từ Phase2; Phase8 có một run kỹ thuật thất bại trước run hoàn chỉnh. Không thể coi đây là test hoàn toàn chưa từng được quan sát. Không tune lại trên test trong Phase11. |
| Reproducibility | Đã full historical retraining trong Windows venv mới với supplied asset bundle. Chưa chứng minh Linux/macOS, CPU khác, bare Git clone, bitwise joblib equivalence hoặc package index offline. Không có signed/notarized upstream manifest. |
| HPO/model quality | Hai trial mỗi family, compute budget nhỏ, không tìm global optimum. Tái lập được không chứng minh lựa chọn thống kê tối ưu. OOF horizon chồng lấn; không coi hàng dự báo độc lập. |
| Stockout | Doanh số quan sát không xác định nhu cầu tiềm ẩn; False flag không cho lượng cầu mất. Imputation là giả định quá khứ, chưa được đối chứng với true latent demand. |
| Master/hierarchy | Snapshot không có effective dates, không thể xác minh hierarchy lịch sử không đổi. Metadata có thể cần version theo thời gian ở môi trường khác. |
| Simulator | Lost sales tuần, lead time xác định, không MOQ/capacity/promotion/perishability/pricing. What-if lead time khác cần initialization/warm-up riêng; không đồng nhất score VN2. Adapter official không được chứng nhận đa luồng. |
| Database | SQLite local, một immutable import snapshot, một writer, không incremental schema migration/HA; DB lớn và không nằm toàn bộ trong Git. |
| Dashboard | Local research DSS read-only, không auth/RBAC/gửi đơn thật, không production internet deployment/SLA. What-if historical MA26, không retrain final ML. Kiểm thử trình duyệt Phase10; Phase11 kiểm tra runtime/API/AppTest, không thực hiện lại kiểm tra trực quan toàn bộ. |
| Security | Pattern scan không thấy key theo các mẫu đã kiểm tra; không tương đương không có secrets. `pip check` chỉ compatibility, chưa CVE scan/pentest. Pickle/joblib chỉ load từ nguồn tin cậy đúng checksum. |
| Maintainability | Nhiều module nghiên cứu viết ngắn, type hints chưa đầy đủ; dashboard phụ thuộc FrozenForecaster trong script runner; có assumptions 599 SKU/157 tuần. Mypy chỉ kiểm tra 28 source QA/dashboard, không phải toàn bộ source strict typing. |
| Dependencies | Ba warnings cũ liên quan Pandas categorical và LightGBM eval_set. Phiên bản đã pin; cần protocol/test migration trước nâng dependency. Lock chưa có hash của wheel. |
| Notebooks | Phase11 kiểm tra cấu trúc/syntax tất cả notebook; không chạy lại toàn bộ kernel. Bằng chứng execute notebook là từ các phase trước. |

Không phát hiện bằng chứng cần sửa dự báo/đơn Official Test hiện có trong phạm vi audit. Không chạy lại Official Test để che lỗi; version cũ và hashes được giữ. Những hạn chế trên khiến kết luận phù hợp là **đủ bằng chứng vận hành nghiên cứu local trong phạm vi đã kiểm thử**, không phải chứng nhận production hay bảo đảm sẵn sàng bảo vệ.
