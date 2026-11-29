# Bộ bản thảo đồ án và chuẩn bị bảo vệ

Ngày29/11/2026. Nội dung đã được soạn theo những gì triển khai thực tế. **Chưa phải bản in nộp đã được trường/GVHD duyệt.** Mẫu trường và thông tin hành chính chưa cung cấp; APA7 tạm thời, Markdown là định dạng nguồn.

Mở [bản gộp](THESIS_FULL.md) hoặc [front matter/mục lục](00_FRONT_MATTER.md). Các file01–07 là từng chương, chỉnh sửa được. Templates trong `templates/` là nguồn để tái tạo các file render; nếu sửa số liệu/nội dung có binding, sửa template rồi chạy builder, không sửa file render và làm mất tính nhất quán.

```powershell
.venv/Scripts/python.exe -X utf8 scripts/build_thesis_evidence.py
.venv/Scripts/python.exe -X utf8 scripts/verify_thesis.py
```

Builder không train/tune/replay Official Test, chỉ đọc artifacts và copy hình. Verifier ghi kết quả mới vào `VALIDATION.json`/`VALIDATION.md`; dùng kết quả kiểm tra thật, không coi XMLPhase11 là tests mới củaPhase12. Bảng và số liệu được đối chiếu về nguồn; metadata/citations có mức xác minh riêng.

- [Bibliography APA7](BIBLIOGRAPHY.md), [BibTeX](bibliography.bib), [hồ sơ xác minh nguồn](source_verification/VERIFIED_SOURCES.json).
- [Danh mục bảng/hình](TABLE_FIGURE_INDEX.md), [phụ lục bằng chứng](APPENDIX_EVIDENCE.md), [Data Dictionary đầy đủ](APPENDIX_DATA_DICTIONARY.md), [schemaSQL](database_schema.sql).
- `evidence_ledger.json`: giá trị/định dạng/selector/hash của các số lặp trong văn bản; `render_bindings.json`: vị trí dùng.
- `tables/` và `table_manifest.json`: trích xuất dữ liệu cho bảng định lượng, giữ scope nguyên gốc.
- `figures/` và `figure_manifest.json`: bản copy hình thật, không tạo ảnh kết quả giả; Mermaid source trong chương và `diagrams/`/`docs/diagrams/`.
- `source_read_inventory.json`: inventory/hash/definitions của source dự án được đọc/static parse; không phải chứng nhận semantically correct mọi dòng hoặc kiểm toán toàn bộ thư viện trongvenv.
- `input_snapshot_before.json`: SHA đầu vào raw/model/DB/results trước Phase12; so sau trongvalidation.

Tài liệu bảo vệ ở `docs/`: DEFENSE_QUESTIONS(60câu),ALGORITHM_EXPLANATIONS,DEMO_SCRIPT,PRESENTATION_OUTLINE,DEFENSE_SCRIPT,CONTRIBUTIONS,FINAL_CHECKLIST. [Checklist](../../docs/FINAL_CHECKLIST.md) ghi rõ việc còn thiếu: template/hồ sơ trường, dàn trang, rehearsal, duyệtGVHD vàassetbundle/quyềnphânphối. Không tự gán điểm hoặc tuyên bố sẵn sàng bảo vệ.
