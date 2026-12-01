# Phase Completion Report — Phase 13

Ngày 01/12/2026. **Hoàn thành audit V1 và tài liệu thiết kế V2; chưa triển khai V2.** Trạng thái gate cuối cùng được xác minh trong `reports/phase13/acceptance_gate.json`.

## Mục tiêu và công việc hoàn thành

Kiểm toán độc lập trên commit V1 hiện tại, giữ cả thay đổi người dùng đã commit sau Phase 12, xác minh dữ liệu/code/artifacts và lập lộ trình nâng cấp có temporal/service/reproducibility gates. Không tái tạo project từ đầu hoặc sửa thuật toán đóng băng.

- Baseline V1: `4083d592b0efb1a8741c2831eaef6be66b7e1a00`; tag local `v1-freeze-20261201`; nhánh `v2/phase13-independent-audit`.
- Snapshot 1.051 tệp, ZIP cục bộ 114,18 MiB, CRC/SHA đã kiểm; UI config có checksum/bản copy bổ sung và nằm trong tag. Bản backup gồm cả ignored models/results/DB, loại venv/cache/old QA sandbox.
- Đọc/static parse330 tệp text/code/JSON/notebook của V1, đối chiếu models/metrics/DB và raw files bằng parser/checksums. Không gọi static parse là semantic proof toàn bộ dependencies.
- Fresh Data Audit13CSV:67 stores/297 products/599 pairs/157 weeks/94.043history observations,11 checks pass; source không missing. Historical parquet mới ở thư mục audit khớp byte bản gốc.
- Full current pytest218 tests,0 failures,0 errors,0 skips,3 warnings. Mypy28source files đạt; dashboard realserver28 interactions và6 downloads,12 pages AppTest; không browser visual/responsive rerun trong Phase 13.
- Historical OOF1.297.434 rows,165 bundle training eligibility,192 metric checks khớp; same-orderV1parity16 sets/0cellmismatch. DB integrityok/FK 0,372artifact hashes và818 metric provenance khớp.
- Probe synthetic contract riêng tái hiện constant CatBoost, missing ADI V1, canonical guard và empty-order journal bypass. Các fixture này không thay dữ liệu VN2 hoặc là thực nghiệm V2.
- Finding register19 mục:0 Critical được xác minh,6 High,10 Medium,3 Low. Mỗi mục có file/line/source hash/evidence/reproduce/impact/fix/acceptance/owner/containment. Lỗi đã sửa Phase 11 không tự ghi lại như lỗi mới còn mở.
- GitHub connector xác nhận repoPrivate; chỉ đọc metadata. Không fetch remotecommits, push, forcepush hoặc đổi visibility.

## Tệp tạo mới và chỉnh sửa

Đủ đầu ra bắt buộc: `docs/PHASE13_AUDIT.md`, `V2_RESEARCH_PLAN.md`, `V2_EXPERIMENT_PROTOCOL.md`, `V2_ACCEPTANCE_CRITERIA.md`, `V2_IMPLEMENTATION_ROADMAP.md`; `reports/phase13/audit_findings.json`, `baseline_snapshot.json`.

Bổ sung Phase 13plan/completion/knownissues, helpers audit trong `reports/phase13/`, source inventory, contractprobes, fresh check XML/logs, dataaudit, verifiedscores, UIconfigaddendum, repositorymetadata và finalgate/artifactmanifest. `PROJECT_STATUS.md` và `CHANGELOG.md` là hai tệp V1 được cập nhật có chủ đích, đã có bản trước trong snapshot. Không đổi source/config/test/dashboard/reference/model/DB/results V1.

## Thuật toán đã triển khai

**Không triển khai thuật toán nghiên cứu V2 trong Phase 13.** Chỉ có mã hỗ trợ capture/read/check/report/gate. Các policy grid/service targets/seed/HPObudget/nestedfolds trong docs là thiết kế, không kết quả đã chạy và không phê duyệt tự động Phase 14–20.

## Lệnh và evidence thực tế

```powershell
.venv/Scripts/python.exe -X utf8 reports/phase13/capture_baseline.py
.venv/Scripts/python.exe -X utf8 reports/phase13/run_checks.py
.venv/Scripts/python.exe -X utf8 reports/phase13/inspect_v1.py
.venv/Scripts/python.exe -X utf8 scripts/run_data_audit.py --report-dir reports/phase13/data_audit --processed-dir reports/phase13/processed
.venv/Scripts/python.exe -X utf8 reports/phase13/build_findings.py
.venv/Scripts/python.exe -X utf8 reports/phase13/build_audit_report.py
.venv/Scripts/python.exe -X utf8 reports/phase13/finalize_gate.py
```

Capture/check runner cố ý từ chối ghi đè evidence đã có; không lặp các lệnh đó vào cùng folder để làm mất lần cũ. Phase 13 dùng workers/read-only helpers vì main QA/thesis verifiers cũ có write side effects vào pointer/report V1.

Runtime có instrument: snapshot25,58 s; inspect/probe4,84 s; fullQA368,92 s (bao gồm subprocess/model fixture tests/realserver). Các job có chạy chồng thời gian nên không cộng thành totalwallclock. Dataaudit exit0 nhưng chưa instrumentelapsed riêng. Không đo HPOpilot, không fresh cleanvenv build/retrain/full restore trong Phase 13; các bằng chứng clean retrain trước đó thuộcPhase11.

## Kết quả V1 được xác minh

| V1 experiment | Cost Week3–8 (EUR) | Fill rate (%) |
|---|---:|---:|
| Official Benchmark |4.334,0|89,7490|
| Croston + Order-up-to |4.012,4|80,2872|
| LightGBM mask+scale |4.065,0|78,2712|

Nguồn: frozen comparison.csv và fresh parity/reconciliation; CSV trích tại `reports/phase13/v1_verified_scores.csv`. Không đặt các số này thành mục tiêu V2. Fresh parity là scorer diagnostic trên orders cũ, không original benchmark entrypoint run mới hoặc V2 Official Test. Giảm cost đi kèm giảm service, không có nghĩa tăng lợi ích mọi mặt.

## Vấn đề còn mở và rủi ro

High: effective config/seed; legacy importer bypass; write-overwrite paths; thiếu service constraint; không có unseen external test; asset handover chưa đủ cho bare clone. Tất cả có containment hiện tại và downstreamowner. Không chuyển thành resolved chỉ vì đã có kế hoạch.

Medium/Low gồm constant inputs/ADI missing, tuning/seed/ablation/quantile/statistical limits, hardcode, security scope/registry, coupling và academic submission pending. Xem `V2_KNOWN_ISSUES.md`; không lấy fulltest pass làm chứng nhận an toàn cho mọi input hoặc production.

## Acceptance Gate

**PASS cho phạm vi audit Phase 13** khi `finalize_gate.py` xác nhận đủ deliverables, source anchors, coverage, fresh checks, backup/ref/config và invariance. **V2 implementation/research readiness: NOT STARTED/PARTIAL**, chưa gọi model/policy V2 đạt yêu cầu hoặc mục tiêu service khả thi.

Điều kiện sang Phase 14: người dùng review gate và cho tiếp tục, giữ isolation V1, chấp thuận thiết kế temporal/provenance và các điểm pending. Budget chính thức cần training-only pilot ởPhase15 trước outer; service feasibility/grid phải khóa trước outer, không thiết kế lại theo kết quả. Nếu phát hiện Critical mới, dừng phần phụ thuộc và báo thay vì tự vượt gate.

**Dừng trước Phase 14.** Không tạo commit/push công khai, không tự chạy các phase sau. Local commit nếu lưu sẽ chỉ chứa tài liệu/audit evidence Phase 13; main/tag V1 giữ nguyên.
