# Phase13 audit evidence

Ngày 01/12/2026. Bắt đầu từ [báo cáo audit](../../docs/PHASE13_AUDIT.md), [completion report](../../docs/PHASE13_COMPLETION_REPORT.md) và [acceptance_gate.json](acceptance_gate.json).

## Các bằng chứng

- `baseline_snapshot.json`: 1.051 tệp V1 với SHA/size/trackedness, resources, Git/ref và archive checksum. `v1_working_assets_snapshot.zip` là backup local/ignored,114,18MiB, không phải asset đã upload GitHub.
- `baseline_config_addendum.json` và `v1_streamlit_config.toml`: UI config ngoài main working-file inventory, có bản copy và Git blob tại V1 tag.
- `source_inventory.json`:330tệp text/code/JSON/notebook được đọc/static parse; không thay thế review semantic hoặc kiểm toán dependency.
- `data_audit/`: schema/key/domain/calendar/snapshot/hierarchy checks mới; `processed/` có historical export tái tạo riêng, không ghi đèV1.
- `checks/`: freshpytestXML/logs,mypy,dependency/provenance/OOF/parity/DB/security,realserver smoke/OpenAPI/download evidence và summary. Mypycache bịignore; không coi cache là handover asset.
- `contract_probes.json`: synthetic API-contract cases, không dữ liệu VN2 hoặc kết quả V2.
- `audit_findings.json`:19findings/25coveragegroups ở `coverage_matrix.json`; fix/acceptance/owner/containment là kế hoạch, không có nghĩa đã sửa V2.
- `verification_summary.json`/`v1_verified_scores.csv`: số kiểm tra thật/đối chiếuV1, không mục tiêu performanceV2.
- `github_readonly.json`: repoPrivate được connector xác nhận, không remote writes/commits fetch. `secret_path_presence.json`: chỉ presence tại một số path, không đọc giá trị secrets.
- `artifact_manifest.json`: hash tệp audit/documentation cuối, loại chính manifest/cache/ZIP; ZIP có digest trong baseline. Các helper Python chỉ làm audit và không thay thuật toán nghiên cứu.

## Cách dùng và giới hạn

`capture_baseline.py`/`run_checks.py` từ chối overwrite evidence đã có. Không gọi các legacy main verifiers trong V1 nếu muốn giữ oldlatest/reports. Các lệnh đã chạy được liệt kê trong completion report; Phase13 không phải cleanenvironment/fullretrain/fullrestore mới hoặc V2 Official Test.

Muốn thử restore, dùng thư mục mới và verifySHA trước khi chạy, giữ main/tag V1. Không giải nén đè workspace đang phát triển, không push backup/largeDB/modelbinary vào Git thông thường. Quyền phân phối raw/PDF và workflow asset package được giao Phase19, không được suy từ Private thành quyền công khai.

Gate PASS chỉ cho audit13; V2 chưa triển khai vàHigh vẫn cóowner downstream. Dừng trướcPhase14 theo yêu cầu người dùng.
