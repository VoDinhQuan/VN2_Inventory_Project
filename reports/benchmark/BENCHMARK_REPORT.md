# Báo cáo Phase 2 — Benchmark và simulator parity

Ngày 27/11/2026 (Asia/Saigon). Run nghiệm thu: `20261127T181041_a938554a`; xem reproduction.json và parity_summary.json trong folder đó. Run trước `20261127T180745_14739843` được giữ, kết quả benchmark/parity giống nhau; lần chạy sau xác nhận source cuối cùng sau chỉnh API pandas và tính di động của đường dẫn manifest, không thay policy hoặc tham số.

## Công việc và kết quả thực tế

Đã đọc toàn bộ ba script chính thức và README, kiểm tra Phase 1/reference hashes. Chạy bản copy byte-identical của original CLI `vn2_play.py vn2_benchmark.py`, sau đó chạy `vn2_simulate.py` trên sáu file do exporter riêng xuất. Không sửa code benchmark, MOVING_AVERAGE=13, COVERAGE=4, chi phí hay dữ liệu để ép khớp.

| Phạm vi | Official chạy thật | Own engine | Công bố README |
|---|---:|---:|---:|
| Setup Week 1–2 |913,8 EUR|913,8 EUR|913,8 EUR|
| Score Week 3–8 |4.334,0 EUR|4.334,0 EUR|4.334,0 EUR|
| Tổng Week 1–8 |5.247,8 EUR|5.247,8 EUR|5.247,8 EUR|

Không có khác biệt benchmark cần truy nguyên. Các con số này chỉ là expected của kiểm chứng/tài liệu, không nằm trong thuật toán inventory_engine/state/policy. Raw setup là913,8000000000001, không sửa raw để bỏ sai số binary float.

Parity dùng cùng initial state, cùng demand và **cùng sáu đơn** do original CLI sinh: 599 SKU × 8 tuần × 10 trường =47.920ô. Mismatches=0, max_abs_diff=0 cho từng SKU/tuần/trường. Weekly max_abs_diff=1,1368683772161603e−13, dưới tolerance tuyệt đối1e−9, tương đối0. Quantity tolerance=0. Setup/score và toàn bộ tổng tuần cũng khớp.

Hai case kỹ thuật định trước (zero orders, fixed7units) kiểm tra thêm tính tổng quát của chuyển trạng thái, đều khớp official; không dùng chi phí của chúng để tối ưu policy. Dữ liệu chi tiết Official Test chỉ lưu trong reports/benchmark/, không dùng chọn mô hình hoặc hyperparameter.

## Kiểm thử và nghiệm thu

Toàn bộ pytest gồm Phase1và Phase2: **70 pass, 0 fail, 0 skip**. Bằng chứng máy đọc: pytest_results.xml. Test tính tay một SKU sáu tuần xác nhận tổng9,4, setup4,2, score5,2; mất cầu không trở thành backorder. Các case khác kiểm tra lead time0/1/2/3, review2, nhận đúng một lần, cộng các shipment cùng hạn, pipeline ngoài horizon, zero demand/inventory, cost cấu hình/cumulative, schema submission và policy không nhìn tương lai/sửa live state.

Lần chạy đầu70testpassnhưng có49cảnh báo dayofweek deprecated từ code riêng. Đã đổi sang day_of_week và chạy lại toàn bộ; không chỉnh official source hoặc logic quyết định. Benchmark và parity vẫn giữ nguyên kết quả. Không phát hiện lỗi kiểm thử còn tồn tại ở lần nghiệm thu.

## File bàn giao

- src/inventory_state.py: trạng thái và pipeline tuần tuyệt đối, validation.
- src/inventory_engine.py: config, step/run/replay và tổng hợp độc lập.
- src/inventory_policy.py: PolicyContext và InventoryPolicy Protocol.
- src/official_adapter.py: opt-in adapter, bản copy tạm, CLI nguyên bản, parity.
- src/submission.py: normalize/export đơn theo khóa/template.
- scripts/reproduce_benchmark.py và scripts/verify_simulator.py.
- tests/test_inventory_engine.py, test_lead_time.py, test_official_parity.py, test_submission.py.
- docs/PHASE2_PLAN.md, docs/INVENTORY_SIMULATION.md; cập nhật AGENTS, status, changelog và acceptance criteria.
- reports/benchmark/: log, manifests/hash, sáu đơn nguyên bản và roundtrip, chi phí tuần, own/official states, field parity, pytest XML.

## Lệnh thực thi

```powershell
.\.venv\Scripts\python.exe scripts/reproduce_benchmark.py
.\.venv\Scripts\python.exe scripts/verify_simulator.py
.\.venv\Scripts\python.exe -m pytest -q --junitxml=reports/benchmark/pytest_results.xml
```

## Giả định, giới hạn và kiến thức bảo vệ

Reference giữ nguyên theo SHA-256; không ghi bytecode vào đó. Môi trường cô lập là bản copy tạm và subprocess dùng cùng venv, không phải container bảo mật hay environment dependency mới. Chưa chứng thực bộ source/data local với archive upstream; đã chứng thực bản copy với local và local với manifest Phase1. Không có thay đổi dependency.

State initial là khởi tạo, không ép Start−Sales=End của Week0. Orders đặt đầu k đến đầu k+2; forecast origin cuối k−1 nhìn tuần nhận như H3. Pipeline không chịu holding; lost sales bị mất ngay và không trừ tồn tương lai. Cumulative tuần8bao gồm setup, còn score chỉ tuần3–8. Các cấu hình khác default mang nhãn what-if, chưa được xác nhận theo luật VN2.

Tiêu chí Phase2đã đạt: benchmark khớp công bố, full parity, unit tests có expected tính tay, submission roundtrip qua official validator/scorer, code nguồn bất biến. Chưa thực hiện EDA, phân nhóm nhu cầu, feature engineering, chọn mô hình, tối ưu policy hoặc dashboard. Bước tiếp theo chỉ khi người dùng yêu cầu: Phase3EDA trên lịch sử; tuyệt đối không dùng chi tiết reports/benchmark/ để chọn tham số nghiên cứu.
