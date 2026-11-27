# Báo cáo Phase 0

Ngày27/11/2026. Phạm vi: Workspace Audit & Project Planning.

1. **Công việc:** Đọc yêu cầu, cây workspace, README và ba script; kiểm tra header/khóa CSV, reference hash, Python/venv/Git/dependencies; đối chiếu website tổ chức và metadata arXiv. Không phân tích giá trị nhu cầu Official Test.
2. **File:** AGENTS.md (điền nội dung tệp rỗng), PROJECT_STATUS.md, CHANGELOG.md, .gitignore; docs/{PROJECT_PLAN,RESEARCH_DESIGN,ACCEPTANCE_CRITERIA,SOURCES,PHASE0_REPORT}.md; scripts/audit_phase0.py; reports/phase0_audit.json. Không sửa requirements-lock.txt hay reference/.
3. **Phương pháp:** Audit bằng pathlib/csv/hashlib và import metadata để không phụ thuộc loader chưa triển khai. SHA-256 phát hiện thay đổi byte; header và khóa xác nhận schema mà không dùng kết quả test để định hướng mô hình. Kiến trúc Predict-then-Optimize tách dự báo khỏi quyết định để kiểm tra đóng góp riêng.
4. **Lệnh đã chạy:** `rg --files --hidden -g '!.git/**' -g '!.venv/**'`; Get-ChildItem/Get-Content cho cấu trúc và source; `git status --short`; `git log -1 --oneline`; `python --version`; `git --version`; `.venv/Scripts/python.exe --version`; `.venv/Scripts/python.exe -m pip check`; `.venv/Scripts/python.exe scripts/audit_phase0.py`. Git log báo chưa có commit, là trạng thái repository chứ không phải lỗi phần mềm. Mở hai URL trong SOURCES để kiểm chứng tài liệu.
5. **Kết quả thật:**13CSV,599 khóa mỗi tệp,67stores,297products; cùng thứ tự; lịch sử157tuần và snapshot cuối thêm8tuần; import8thư viện đạt; lock khớp; pip check không có dependency hỏng. Đây là kết quả audit, chưa có kết quả ML hoặc chi phí mô phỏng. Chi tiết máy đọc nằm trong JSON.
6. **Kiểm tra:**7 audit checks đạt sau sửa kỳ vọng số tệp18;0fail. Unit/integration tests:0chạy,0fail,0skip. Chưa có bộ test ứng dụng để chạy pytest; không coi audit checks là chứng minh tính đúng của simulator.
7. **Tồn tại:**Chưa có commit; chưa chứng thực bộ reference với archive upstream; chưa audit giá trị/missing; chưa benchmark/parity. Python mặc định khác venv. Không có lỗi import hoặc dependency được phát hiện.
8. **Giả định:**Bộ reference hiện có là đầu vào làm việc; xác nhận nguồn gốc đầy đủ còn pending. Dùng Python3.11.9 đã cài. Kế hoạch validation và database là dự kiến, sẽ chốt ở đúng phase. Không giả định nhà bán lẻ cụ thể.
9. **Hạn chế/rủi ro:**In Stock chứa tương lai, có thể sai; doanh số bị censored; không biết cầu mất thật. PDF mới kiểm kê/checksum, chưa đọc toàn văn. reference/university rỗng. Public test dễ bị dùng vô ý khi chọn tham số; cần cô lập giao thức như RESEARCH_DESIGN.
10. **Kiến thức bảo vệ:**Dự báo tốt chưa chắc giảm chi phí vì shortage/holding bất đối xứng và lead time; lost sales không chuyển thành nợ đơn; inventory position gồm cả hàng đang về; H3 liên quan tuần nhận đơn sau hai tuần; SHA-256 chỉ chứng minh bất biến, không tự chứng minh nguồn gốc; rolling validation giữ chiều thời gian; số công bố khác số tái lập.
11. **Nghiệm thu:**Phase0 đạt phạm vi kiểm kê và lập kế hoạch. Những kiểm chứng giá trị dữ liệu, benchmark, mô hình, phần mềm và luận văn chưa đạt vì thuộc giai đoạn sau; không đánh dấu hoàn thành toàn đồ án.
12. **Tiếp theo:**Khi người dùng yêu cầu Phase1: đọc lại status/rules, đối chiếu hash, xây loader/schema validation/dictionary và báo cáo data quality; chỉ dùng training history cho phân tích chọn mô hình.

## Tự kiểm tra trong PowerShell

Chạy từ thư mục dự án:

```powershell
.\.venv\Scripts\python.exe scripts/audit_phase0.py
.\.venv\Scripts\python.exe -m pip check
git status --short
Get-Content -Encoding UTF8 PROJECT_STATUS.md
Get-Content -Encoding UTF8 reports/phase0_audit.json
```

Audit ghi lại JSON môi trường hiện tại và checksum; giữ bản trước nếu muốn so sánh hai thời điểm. Các checks đều phải true trên workspace hiện tại. Đối chiếu kế hoạch/nguồn trong docs/. Không chạy vn2_play.py hoặc vn2_simulate.py trong Phase0.
