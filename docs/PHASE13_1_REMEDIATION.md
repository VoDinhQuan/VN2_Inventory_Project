# Phase 13.1 — Audit remediation và Acceptance Gate

Mã mới: `audit_tools/phase13_1/`. Không sửa helpers trong `reports/phase13/` hoặc reviewer ban đầu. Các entry points legacy chỉ là evidence lịch sử, **không dùng để tạo audit run mới**. Không đóng 19 findings nghiên cứu gốc; resolution IR13-001..004 chỉ áp dụng công cụ mới.

## Hợp đồng evidence

`contracts.py` định nghĩa schema version **13.1.1** cho bản chốt, kiểu/trường bắt buộc, duplicate-key rejection, severity hợp lệ, mapping 25 coverage groups có ID/name duy nhất và danh sách checks bắt buộc. Đây là validator Python với schema kiểm tra tường minh, không phụ thuộc một thư viện JSON Schema ngoài môi trường hiện có. Thiếu/trống/không thể đọc/inconsistent đều raise EvidenceError và không publish PASS. Các candidate trước dùng schema 13.1, được giữ nguyên nhưng không là bản nghiệm thu cuối; source ứng với candidate được lưu trong `reports/phase13_remediation/implementation_versions/` dưới ZIP local có manifest.

`validator.py` đọc manifest và hash/size mọi artifact; từ chối path traversal/symlinks/unsealed extras. XML pytest được parse thật, kiểm counters/failure/error/skip và test IDs duy nhất. Collection-only và collection khi thực thi được ghi bằng pytest plugin; cả hai phải khớp XML identity `(classname, name)` và không rỗng. Không hardcode số tests. Source anchors findings được đối chiếu bytes/line; severity counts tính lại. Source của công cụ phải khớp hash đã lưu trước tests.

Checkpoint bảo toàn là trust anchor do caller cung cấp SHA-256: validator không chấp nhận đổi checkpoint trong bundle rồi tự hash lại. Giống mọi manifest local, SHA là integrity chứ không chữ ký độc lập chống một người có quyền sửa cả code và trust anchor. Commands/logs/exit codes được runner bắt trực tiếp; in-process checks được ghi rõ, không giả là subprocess. Mỗi subprocess có JSON checkpoint/log/runtime, kể cả failure/timeout.

Mỗi dòng checks phải khớp chính xác execution record JSON đã seal; thiếu record hoặc record báo lỗi mà summary báo thành công đều bị từ chối. `kind=subprocess` yêu cầu exit code nguyên 0; `kind=in_process` dùng exit_code=null vì không có subprocess. Gate đã lưu (nếu có) phải khớp verdict tính lại, schema, counts, test runs và run ID. Hai mismatch này đã được tái hiện trên sandbox copy của candidate 13.1; probe lưu riêng, không sửa bản gốc và không được bỏ qua vì full tests trước đó đã đạt.

## Invariance

`inventory.py` kết hợp actual filesystem SHA với Git tracked/untracked/ignored lists. So sánh thêm/xóa/đổi bytes; rename báo cặp same-hash khi có thể (rename kèm edit vẫn được nhận là delete+add). `.gitignore` không cấp phép source mới. File executable/source trong cache hoặc outputs vẫn bị kiểm. Symlink bị từ chối vì không có contract bảo toàn link.

Allowlist rõ: `.git/`, `.venv/` và các sandbox môi trường cũ `reports/qa/{clean_env,work,wheelhouse}/` nằm ngoài research snapshot; cache chỉ bỏ qua non-source generated files. Namespace code mới chỉ `audit_tools/phase13_1/` và package init; docs mới là bốn tên PHASE13_1_PLAN/REMEDIATION/COMPLETION_REPORT và V2_EXPERIMENT_PROTOCOL_AMENDMENT_13_1. `reports/phase13_remediation/` cho artifacts không executable. Mutable V1 chỉ PROJECT_STATUS.md/CHANGELOG.md. Cache `.pyc` được miễn, `.py` ẩn trong cache không được miễn. Venv là trust boundary có khai báo, không gọi việc bỏ qua venv là audit dependency security.

## Write-once và publication

`publication.py`: mỗi run có ID timestamp Asia/Saigon + UUID; reservation bằng mkdir độc quyền và không tái dùng failed IDs. Destination tồn tại bị từ chối. Runner ghi staging cùng filesystem, logs/outputs hoàn tất trước khi seal evidence, chạy validator, ghi gate, rồi seal final manifest và xác minh lại trước atomic rename. Không ghi accepted folder hoặc frozen directories. Trên Windows, rename từ chối destination đã tồn tại; reservations cung cấp single-writer contract cho các writer dùng cùng API.

Guard áp dụng cả API trực tiếp: Run/write_json/render_report không được ghi trong workspace thật ngoài namespace remediation, kể cả caller không truyền hoặc cố thay workspace. Directory đã có `artifact_manifest.json` và mọi hậu duệ đều bị từ chối ghi thêm bằng API này. Việc kiểm tra checkpoint ban đầu nằm trong Run context để failure cũng giữ log. Hash source bao gồm package init cha, modules và tests. Guard không phải quyền filesystem chống người dùng tự gọi Path.write_text; đây là contract của công cụ audit.

Failure được giữ dưới `failures/run_id/`, có logs, failure.json và failure_manifest.json để xác minh checksum; không giữ PASS gate/final success manifest. Staging bị dừng đột ngột có thể còn để forensic và reservation; không tự coi accepted. Không tự xóa hoặc tái sử dụng; cần operator kiểm tra nếu dọn. Regression kiểm lần chạy thứ hai, sentinel, duplicate reservations/IDs và partial failure. Nếu storage hỏng hoặc hết dung lượng đến mức không thể ghi log, không có bảo đảm lưu log thành công; không publish accepted run trong tình huống đó.

## Báo cáo và protocol

`reporting.py` tính counts từ records cho header/summary/table/conclusion, kiểm JSON và Markdown khớp; severity hoặc input counts sai bị từ chối. Không sửa register gốc để giảm findings. `protocol.py` chỉ xác minh số học chronology; amendment 13.1-A1 làm rõ 38 origins/H1–H3 so với 40 demand weeks và tail 155–156. Không có forecast/model/policy V2 nào được chạy.

## Chạy an toàn

```powershell
.venv/Scripts/python.exe -m audit_tools.phase13_1.runner --protected-snapshot reports/phase13_remediation/preflight_20261201T234947_36c3df1a/protected_snapshot.json --output-dir reports/phase13_remediation
```

Mỗi lần chạy tự sinh run ID; cũng có `--run-id`. Không chạy lại vào ID cũ. Pipeline chạy pip check, collection/regression, collection/full suite gồm tests hiện tại và tests mới, V1 manifest worker read-only, source/baseline/legacy-artifact integrity, protocol và report consistency. Logs bắt buộc được lưu. Chưa có clean install/retrain, browser visual, dependency CVE hoặc HPO mới trong scope này.

Có CLI validator read-only, không chạy lại tests hay sửa bundle:

```powershell
.venv/Scripts/python.exe -m audit_tools.phase13_1.validator --run-dir <accepted-run-directory> --expected-baseline-sha256 <trusted-checkpoint-sha256>
```

Thay hai placeholder bằng run và SHA trong completion report. CLI trả exit 0 chỉ khi validator thật đạt; lỗi trả exit 1/FAIL, tham số thiếu do argparse trả exit 2. Test CLI dùng subprocess thật trên fixture hợp lệ và fixture thiếu artifact. Không lấy SHA mới từ một checkpoint đã bị sửa làm chứng nhận độc lập.
