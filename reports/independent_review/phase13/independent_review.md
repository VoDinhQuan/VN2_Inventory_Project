# Independent review — Phase 13

Ngày 01/12/2026. Đối tượng: commit `889878c7`, V1 baseline `4083d592`, tag `v1-freeze-20261201`.

## Kết luận: PARTIAL PASS

Bằng chứng hiện có về dữ liệu, tests và chi phí V1 được kiểm chứng lại trong phạm vi dưới đây. Tuy nhiên, gate tự động và helpers tạo báo cáo có lỗi đã tái hiện, nên không xác nhận PASS vô điều kiện cho toàn bộ Phase 13. Không có bằng chứng từ lần review này cho thấy cần sửa mô hình hoặc chạy lại Official Test. Phase 14 chưa được bắt đầu.

Review thực hiện lại trên commit đã chốt và sandbox tách biệt, không mặc định báo cáo hoàn thành đúng. Đây vẫn là cùng agent/workspace, không phải chứng nhận bởi người phản biện bên ngoài hoặc môi trường độc lập hoàn toàn.

## Phạm vi và phương pháp

Đọc 7 file Python mới, diff của 67 tệp và root status/changelog, protocol/configurations liên quan; parse lại mã mới; đọc logs/XML/artifacts và code/tests temporal, inventory, metrics, model factories. Manifest gồm 58 tệp audit và 8 tài liệu được băm lại. Đọc/hash từng member trong ZIP, không chỉ tin CRC đã lưu. Review không mở rộng sang triển khai V2.

Lệnh tái lập (chỉ chạy vào thư mục review mới; evidence write-once):

```powershell
.venv/Scripts/python.exe -X utf8 reports/independent_review/phase13/verify_review.py
.venv/Scripts/python.exe -X utf8 reports/independent_review/phase13/probe_helpers.py
.venv/Scripts/python.exe -X utf8 reports/independent_review/phase13/write_report.py
```

Mã review chứa fixtures metadata/Git repo nhỏ trong temp; không tạo dữ liệu VN2 giả, không train mô hình V2. Fresh pytest có fit các model nhỏ trong unit tests; điều này không phải HPO/thực nghiệm mới. Không gọi legacy QA main có side effects vào latest pointers.

## Kết quả thực thi

- Fresh pytest: **218 tests**, 0 failures, 0 errors, 0 skipped. XML: `tests.xml`; warnings và runtime chính xác: `pytest.log`.
- XML gốc: 218 cases, 218 case IDs duy nhất. Đối chiếu với log gốc; không chỉ đọc con số trong completion report.
- Manifest: file mismatch=0, document mismatch=0; 19 source anchors hợp lệ, severity đếm lại {'High': 6, 'Medium': 10, 'Low': 3}.
- ZIP: SHA đúng=True; 1051 members, missing=0, extra=0, member hash mismatch=0. Đây là kiểm tra archive/readability/hash, không phải full clean restore/retrain.
- Historical đọc lại từ loader: {'rows': 94043, 'pairs': 599, 'weeks': 157, 'zeros': 40614, 'missing_sales': 0, 'false_flags': 10517, 'zero_true': 30097}. Các số khớp Data Audit Phase13; không dùng Official demand để tuning.
- Saved score so với canonical comparison: max diff=0.0; score − holding − shortage max abs=4.547473508864641e-13 EUR (tolerance 1e-9).
- Tệp đã tồn tại thay đổi trong khi checks chạy: []. So với baseline trước Phase13, chỉ ['PROJECT_STATUS.md', 'CHANGELOG.md'] thay đổi có chủ đích.

| Lệnh mới | Exit code | Runtime (s) |
|---|---:|---:|
| pytest | 0 | 173.49 |
| provenance | 0 | 2.11 |
| research | 0 | 7.55 |
| parity | 0 | 7.06 |

Chi tiết dòng lệnh/runtime trong `evidence.json`. Research worker xác minh OOF support, fit cutoff/target eligibility và recompute metrics; parity worker chỉ chấm cùng bộ orders V1 đã lưu. Không tạo orders mới hoặc chọn policy bằng test.

## Phân loại findings mới

0 Critical, 0 High, **3 Medium, 1 Low** trong review này. Không thay thế hoặc đóng 19 findings gốc (6 High vẫn open/contained); hai register có scope khác nhau, không cộng thành tổng lỗi V1.

### IR13-001 — Medium: Gate có thể PASS khi bằng chứng rỗng hoặc XML hỏng

- File: `reports/phase13/finalize_gate.py:28`.
- Bằng chứng/phương pháp: evidence.json: gate_negative_controls; 0 tests/không subchecks; findings rỗng và 25 coverage rỗng; XML không hợp lệ đều được thử với main() thật, OUT chuyển sang temp.
- Ảnh hưởng: Gate tin status tổng hợp, all([]) đúng và chỉ đếm coverage. Gate không tự xác thực XML hay artifact_manifest. Các file metadata gốc hiện có bằng chứng thật, nên không suy ra 218 tests là bịa.
- Sửa cụ thể: Validator phiên bản mới phải đối chiếu XML với tập test thu thập thực tế, yêu cầu subchecks đầy đủ, schema/IDs coverage, severity counts tính lại và hashes manifest; fixture âm phải bị reject. Không hardcode số test 218 làm chuẩn chất lượng.
- Containment: Trong lần review này đọc XML độc lập, chạy lại suite/workers và xác minh toàn bộ manifest. Không dùng gate cũ một mình để cấp phép phase sau.

### IR13-002 — Medium: Invariance gate không phát hiện source mới chưa được theo dõi

- File: `reports/phase13/finalize_gate.py:40`.
- Bằng chứng/phương pháp: helper_probes.json: untracked_git_control. Git repo tạm có src/untracked_algorithm.py, status thấy ?? nhưng lệnh diff cùng dạng của gate trả chuỗi rỗng.
- Ảnh hưởng: Baseline chỉ lặp tệp đã biết; git diff không báo untracked/ignored additions. Chưa phát hiện source nghiên cứu mới trong workspace thật; đây là lỗi độ bao phủ của guard.
- Sửa cụ thể: Quét cả actual file inventory và git ls-files --others, xét ignored executable/source additions theo allowlist; so added/removed/changed files với baseline và phân biệt cache. Test thêm file tracked/untracked/ignored phải bắt được.
- Containment: Lần review đối chiếu diff 67 tệp và inventory thực của các thư mục core; các tệp review nằm riêng, không phải thuật toán V2.

### IR13-003 — Medium: Helpers report/inspect có thể ghi đè evidence Phase 13 đã chốt

- File: `reports/phase13/build_audit_report.py:61`.
- Bằng chứng/phương pháp: helper_probes.json: existing_report_overwritten_without_refusal=true khi main() được chạy hai lần trong sandbox. Các write_text trong inspect_v1.py, build_findings.py và finalize_gate.py cũng không có guard tồn tại.
- Ảnh hưởng: Capture/check runner có guard nhưng các helper còn lại không write-once. Chạy lại lệnh trong completion report có thể làm manifest cũ mất hiệu lực. Không có evidence gốc nào bị ghi đè trong review này.
- Sửa cụ thể: Đầu ra phiên bản mới nhận --output-dir/run_id, từ chối mọi destination tồn tại trước khi ghi; atomic publish manifest sau khi thành công; regeneration không sửa accepted run. Test sentinel bất biến qua lần chạy thứ hai.
- Containment: Không chạy lại helpers vào reports/phase13; mọi thử nghiệm trong temp hoặc reports/independent_review/phase13.

### IR13-004 — Low: Số lượng severity trong phần mở đầu báo cáo được ghi cứng

- File: `reports/phase13/build_audit_report.py:65`.
- Bằng chứng/phương pháp: helper_probes.json: input sửa thành High=5/Medium=11 trong sandbox, nhưng header vẫn 6High/10Medium; summary JSON dùng counts mới.
- Ảnh hưởng: Bản Phase13 hiện tại khớp 6High/10Medium. Lỗi chỉ tái hiện khi refresh finding register; có thể gây mâu thuẫn báo cáo sau này.
- Sửa cụ thể: Tính counts trực tiếp từ finding records cho cả header, summary và conclusion; kiểm tra counts do input cung cấp; test đổi severity phải cập nhật mọi chỗ và giữ bản accepted cũ.
- Containment: Đối chiếu hiện tại bằng Counter độc lập; không sửa register hoặc báo cáo đã chốt.

## Đánh giá các nghi vấn người dùng yêu cầu

| Nội dung | Kết luận có giới hạn và bằng chứng |
|---|---|
| Code tạo nhưng chưa chạy | Không có thuật toán V2 mới. 7 helpers parse được; gate và report generator đã thực thi lại trong sandbox. Không chạy lại capture/formatter/inspect vào output accepted vì sẽ ghi đè; compile/parse không chứng minh mọi nhánh đúng. IR13-001..004 là nhánh thiếu kiểm thử bị phát hiện. |
| Tests viết nhưng chưa chạy | Suite gốc 218 cases có XML/log; suite hiện tại chạy lại. Không có test case mới trong Git diff Phase13. 218 tests kiểm tra V1, không bao phủ đầy đủ helpers Phase13. |
| Test chỉ kiểm tra hardcode | tests/test_inventory_engine.py:15 có bảng tính tay một SKU và conservation; test_lead_time.py kiểm receipts độc lập; test_metrics.py kiểm MAE/RMSE/WAPE/MASE bằng ví dụ nhỏ. Expected constants hợp lệ, khác việc chép output của engine. Có cả future perturbation và mutation rejection. Không suy ra mọi test đều mạnh. |
| Mô tả thuật toán/YAML | Factories V1 đặt seed/threads cố định; model_training early-stop=10. YAML sampler seed có tác dụng nhưng không điều khiển toàn bộ model knobs. P13-001 đã mô tả đúng; test_qa_regressions.py kiểm canonical guard. V2 YAML/protocol chưa triển khai, không đánh giá như code đã chạy. |
| Leakage/temporal | tests/test_features_leakage.py, test_target_alignment.py, test_forecasting.py, test_model_inference.py và research worker chạy lại; perturb future sales/flags, training labels≤cutoff và fit vocab/scale được kiểm trong các case đó. Không có source nghiên cứu mới ở Phase13. Không tuyên bố proof mọi đường code; external test đã quan sát, disclosed P13-007. |
| Numerical correctness | Hand expectations + lead times 0/1/2/3, lost sales, pipeline, cost được pytest kiểm; research metrics recompute và same-order parity mới exit0. Score/cost tự cộng lại và so CSV gốc ở evidence.json. |
| Edge cases/demo | Suite chạy zero history/demand/inventory, missing/short data, unknown category, WAPE0, quantile crossing, empty dashboard, missing model/results (tests/test_qa_regressions.py, test_qa_dashboard.py). V1 constant CatBoost và missing ADI vẫn là giới hạn đã công khai, không nói đã sửa toàn pipeline. |
| Provenance/reproducibility | ZIP member hashes + manifest/source anchors + journal worker đạt. Local raw authenticity không tương đương xác thực upstream; không có fresh clean-environment install/full retrain. Bare clone assets thiếu vẫn P13-014. |
| Báo cáo/số liệu bị bịa | Dữ liệu và số hiện tại đối chiếu được. IR13-004 là bug generator khi register thay đổi, không phải bằng chứng số trong bản hiện tại bị bịa. Header/log hardcode không thay thế recomputation. |
| Tối ưu bằng test/bỏ kết quả bất lợi | Diff Phase13 không có training/policy change; commands audit chỉ replay orders cũ. Không chứng minh được tuyệt đối mọi thao tác ngoài logs. Protocol không gọi Official đã thấy là unseen; cost giảm kèm fill giảm được báo cả benchmark và Croston/ML. |
| Scientific claims | Chấp nhận các số mô tả có artifact. Không chấp nhận suy diễn global optimum, recovered true demand, statistical superiority, external generalization hoặc V2 implementation từ protocol. Các claim này không được Phase13 công bố là đã chứng minh; secondary stockout scenario và budgets vẫn pending. |
| Dashboard/security | Fresh full pytest gồm AppTest; log realserver 28 tương tác/6 downloads thuộc run Phase13 cũ có hash. Review này không chạy lại realserver, browser visual/responsive, CVE scanner hay pentest; không xác nhận an toàn production. |

## Quyết định và điều kiện khắc phục

**PARTIAL PASS** cho Phase13 xét toàn bộ code audit và độ tin cậy gate. Phần dữ liệu/artifact/test/canonical numeric verification đạt trong phạm vi checks; gate/helper robustness chưa đạt đầy đủ. Để nghiệm thu lại, thêm validator có version/run riêng và negative-control tests theo IR13-001..004; bảo toàn accepted evidence cũ và đối chiếu checksums trước/sau. Không âm thầm sửa acceptance_gate.json cũ để biến nhận định review thành PASS.

Không sửa frozen artifacts/source nghiên cứu hoặc tự ý rerun Official Test. Chỉ thêm tài liệu/mã review, và cập nhật root status/changelog để ghi nhận kết luận mới. Mọi sửa đổi helper nên nằm phiên bản audit mới, chưa thực hiện trong review này. Giữ nguyên điểm dừng trước Phase14.
