# Bàn giao offline — Graduation Release

## File bắt buộc và dung lượng

Inventory chính thức: `reports/final_release/20261204_b3712b1c/offline_files.json` và `.csv`, chứa từng đường dẫn tương đối, byte, SHA-256 và vai trò. `offline_files.initial.*` là checkpoint trước cập nhật tài liệu, không dùng kiểm bản cuối. Số file/byte cuối xem `RELEASE_REPORT.md`, không suy từ dung lượng ZIP.

| Thành phần | Vai trò | Kích thước checkpoint đã đo |
|---|---|---:|
| `database/vn2.sqlite3` | Projection đọc: sales, forecast, states, orders, metrics, provenance | 702.697.472 byte / 670,14 MiB |
| `models/phase6/*.joblib` | 165 bundles trong registry; 33 final bundles phục vụ đường inference nâng cao frozen-flags | 11.250.936 byte / 10,73 MiB |
| Results được registry tham chiếu | OOF, Official, policy validation, SHAP/importance/runtime, manifests | Inventory demo chọn 185 file, 31.499.070 byte trước cập nhật docs |
| `data/processed/historical_long.parquet` | Lịch sử đã chuẩn hóa/provenance | Inventory từng file |
| `reference/` | 18 nguồn nghiên cứu và hai thiết kế giữ nguyên đường dẫn | 20 file, 4.844.375 byte; **chỉ inventory, xem quyền bên dưới** |
| `src/`, `scripts/`, `configs/`, `dashboard/`, `.streamlit/config.toml` | Module imports, features/policy config, UI/assets/theme | Giữ cấu trúc tương đối |
| `database/schema.sql` | Fingerprint bắt buộc khớp SchemaInfo | Giữ byte-exact |
| `requirements-runtime.txt`, `requirements-phase10-lock.txt` | Runtime và transitive constraints | Giữ cả file `-c` được tham chiếu |
| Manual, launcher, manifest | Chạy, giải thích và xác minh | Bản cuối theo inventory |

Profile đề xuất giữ đủ **372 Artifacts** được SQLite đăng ký để nút kiểm SHA không mất bằng chứng. Việc xem forecast chính đọc SQLite; đường giải thích nâng cao `flags_mode=frozen_week0` có tải final model và kiểm SHA, nên không bỏ models khi nói đủ mọi chức năng. Feature importance/SHAP/runtime đọc CSV thật bên ngoài DB. Bare clone Git thiếu database/models/results vì `.gitignore`; không phải một bản demo chạy được.

Không mang `.git`, `.venv`, cache, `reports/qa/{work,clean_env,wheelhouse}`, các `**/workspace/`, raw Playwright traces, snapshots DB trùng lặp hoặc file tạm vào bản demo gọn. **Không xóa chúng khỏi repository hiện tại.** Không đổi tên thư mục nguồn và không VACUUM/reimport DB để giảm kích thước: thay byte sẽ phá SHA. Bản demo giữ nguyên những đường dẫn cần cho checksum; toàn bộ kho evidence lớn được lưu riêng để tra cứu.

## Quyền sử dụng và phân phối

Đã đối chiếu README VN2 cục bộ và trang của ban tổ chức: dữ liệu được cho phép sử dụng miễn phí, yêu cầu trích dẫn cuộc thi. [Nguồn chính thức](https://supchains.com/vn2-inventory-competition/). Chưa tìm thấy LICENSE/SPDX riêng quy định đầy đủ việc tái phân phối code/dataset; không suy “free to use” thành giấy phép cấp lại mọi tài sản. PDF `reference/papers/VN2_Winner_Report.pdf` chưa có căn cứ giấy phép phân phối trong workspace. Thiết kế người dùng cung cấp và source đồ án cũng chưa được gán giấy phép công khai mới.

Release này tạo **inventory và công cụ kiểm**, không nén/phát hành raw CSV, PDF, database chứa dữ liệu hoặc model binaries thành gói public. Bản sao nội bộ đang có phục vụ demo vẫn nguyên trạng. Trước khi gửi trọn bộ ngoài nhóm được phép, tác giả cần xác nhận quyền với chủ nguồn/trường; nếu không rõ, người nhận lấy bản nguồn hợp lệ trực tiếp và đối chiếu SHA, không dùng dữ liệu thay thế. Gói chỉ tài liệu/ảnh/kết quả tổng hợp cũng cần giữ ghi nguồn và giới hạn; không tự động upload. Chi tiết ở `REDISTRIBUTION_REVIEW.md` trong hồ sơ release.

## Chuẩn bị máy nhận

1. Dùng Windows và Python 3.11.9 64-bit. Sao chép các file có trong inventory về cùng root; bàn giao tài sản hạn chế qua kênh được phép. Kiểm SHA trước khi chạy joblib; chỉ dùng bundles tin cậy của đồ án.
2. Tạo `.venv` mới; không sao chép venv cũ vì có đường dẫn tuyệt đối. Với máy có mạng/package index phù hợp:

```powershell
py -3.11 -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements-runtime.txt
.venv/Scripts/python.exe -m pip check
```

Máy hoàn toàn offline cần wheelhouse **Windows/Python3.11 đúng phiên bản**, chuẩn bị trên máy tương thích và kiểm quyền/NOTICE dependency. Cài bằng `pip install --no-index --find-links WHEELHOUSE -r requirements-runtime.txt`. Release chưa xây hoặc thử một wheelhouse mới, chưa chứng nhận cài sạch/offline từ số 0. Constraints ghi phiên bản đã quan sát; khả năng tải các phiên bản từ index khác không được bảo đảm bằng việc môi trường hiện tại chạy được.

3. Xóa cấu hình môi trường cá nhân `VN2_DB_PATH`, `VN2_DATA_DIR` nếu chúng đang trỏ sang dataset khác; thao tác này chỉ trên máy nhận, không sửa config nghiên cứu.
4. Tại root kiểm bộ file rồi chạy launcher:

```powershell
.venv/Scripts/python.exe -X utf8 scripts/verify_offline_release.py --manifest reports/final_release/20261204_b3712b1c/offline_files.json
.venv/Scripts/python.exe -m streamlit run dashboard/graduation_app.py --server.address=127.0.0.1
```

CLI trả exit0 khi mọi byte/hash và SQLite integrity/FK khớp. Nó không xác thực tác giả manifest bằng chữ ký; cần lấy manifest/SHA từ bản bàn giao tin cậy. Không chạy `init_database.py`, `import_results.py`, train, optimize hoặc Official Test để khởi động demo. Kiểm đủ sáu trang và tải CSV599 trên máy nhận trước ngày bảo vệ.

`run_dashboard.bat` đã kiểm entry, đường dẫn venv và localhost; lệnh Streamlit tương ứng đã chạy thật bằng harness. Chưa tự động kiểm thao tác double-click/pause của Windows trên máy sạch. Có mạng hay không khi demo: dữ liệu/charts xử lý local; chưa thực hiện thử chặn toàn bộ network của Chrome, font/icon có thể phụ thuộc cache/fallback, không tuyên bố offline visual tuyệt đối đã chứng nhận.
