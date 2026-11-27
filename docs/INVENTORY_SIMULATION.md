# Mô phỏng tồn kho VN2 — Phase 2

Tài liệu mô tả code đã triển khai và đã chạy, không phải đề xuất kiến trúc. Nguồn quy tắc là README, `vn2_simulate.py`, `vn2_benchmark.py` và `vn2_play.py` nguyên bản trong reference. Phase 1 đã kiểm chứng schema, khóa và calendar; Phase 2 dùng dữ liệu test chỉ để tái lập benchmark cố định và kiểm chứng động học, không lựa chọn mô hình/chính sách.

## Trình tự và chỉ số tuần

Week 0 bắt đầu 08/04/2024, là tuần cuối lịch sử; snapshot initial ở cuối tuần đó. Week 1 bắt đầu 15/04/2024. Trước Week k, policy nhìn sales/cờ tới k−1 và state cuối k−1, gồm End Inventory cùng pipeline chưa nhận. Không thấy nhu cầu Week k.

1. Quyết định đơn `Q[k]` trước khi tuần k bán hàng. Đơn này được lên lịch nhận đầu `k+2` trong cấu hình VN2.
2. Nhận những đơn **đã đến hạn Week k**, cộng với End Inventory tuần trước để có Start Inventory tuần k. Đơn mới Q[k] chưa làm tăng Start Inventory khi lead time=2.
3. Nhu cầu đầu vào là doanh số CSV của Week k. Sales thực hiện = min(Start Inventory, demand).
4. Lost sales = demand−Sales; End Inventory = Start Inventory−Sales. Chỉ End Inventory được mang sang tuần sau; lost sales không thành backlog.
5. Thu 0,2 EUR × End Inventory và 1 EUR × lost sales; không thu phí pipeline. Cộng chi phí tuần vào hai cột cumulative.
6. Ở trạng thái cuối k, In Transit W+1 là lượng đến đầu k+1; In Transit W+2 là lượng đến đầu k+2, bao gồm Q[k].

```mermaid
sequenceDiagram
    participant P as Policy trước Week k
    participant S as State cuối k−1
    participant E as Engine Week k
    S->>P: Sales/flags tới k−1, tồn cuối và pipeline
    P->>E: Q[k], hẹn nhận đầu k+2
    S->>E: End Inventory và hàng đến hạn k
    E->>E: Nhận hàng, phục vụ demand[k], ghi lost sales
    E->>S: End Inventory, pipeline còn lại, chi phí cuối k
```

Hai cách nói tương đương: đặt **đầu k → đầu k+2**, hoặc quyết định **cuối t=k−1 → đầu t+3**. Nếu forecast origin là tuần cuối đã biết t, tuần nhận đơn tương ứng H3, không phải H2. Không có lead time ba tuần; đó là khác biệt vị trí gốc đánh số.

| Quyết định | Biết sales tới | Nhận hàng |
|---|---|---|
| Trước Week 1 | Week 0 | Đầu Week 3 |
| Trước Week 2 | Week 1 | Đầu Week 4 |
| Trước Week 3 | Week 2 | Đầu Week 5 |
| Trước Week 4 | Week 3 | Đầu Week 6 |
| Trước Week 5 | Week 4 | Đầu Week 7 |
| Trước Week 6 | Week 5 | Đầu Week 8 |

Week 7–8 không đặt mới. Week 1–2 vẫn mô phỏng và tính chi phí nhưng đơn của người tham gia không thể tác động hai tuần này. Điểm chính thức chỉ cộng Week 3–8; tổng cumulative cuối Week 8 còn bao gồm setup, nên không lấy cumulative cuối cùng làm điểm chính thức trực tiếp.

## Phân tích từng hàm official simulator

Module `vn2_simulate.py`, chưa chỉnh sửa:

| Hàm/lớp | Đầu vào, xử lý và lưu ý |
|---|---|
| OrderError | ValueError chuyên biệt khi đơn vi phạm quy định |
| week_date(week) | WEEK_0+week×7 ngày; xuất YYYY-MM-DD |
| read_table(path) | CSV→DataFrame, set_index(Store,Product); nếu không tồn tại gọi sys.exit |
| sales_file(week,data) | Ghép tên snapshot `Week k - date - Sales.csv`, mặc định Data cạnh script |
| load(data) | Nạp sales Week 8 chứa toàn bộ history+test, In Stock, Master, Initial State, Template. Đây là dữ liệu evaluator; không được chuyển nguyên dict vào model/policy |
| check_order(order,index,name) | Nhận DataFrame có khóa/có index, Series hoặc vector. Yêu cầu đủ số dòng, đúng thứ tự index, đúng một cột lượng; numeric hữu hạn, nguyên, không âm; trả Series Orders kiểu int. Không tự reindex hay làm tròn đơn thập phân |
| play_week(previous,demand,orders) | Thực hiện recurrence bên trên, dịch hai slot pipeline, tính holding/shortage và cumulative. Không mang Missed Sales cũ vào demand mới |
| run(orders,data) | Cần đúng sáu đơn; lặp Week 1–8, validate từng đơn Week 1–6, dùng đơn 0 Week 7–8; trả chín bảng state gồm initial |
| summarize(states) | Cộng các SKU theo từng Week 1–8; Lost Sales lấy từ Missed Sales, In Transit cộng hai slot; Cost=holding+shortage |
| setup(weekly) | Cộng Cost ở SETUP=(1,2), làm tròn một chữ số thập phân |
| score(weekly) | Cộng Cost ở SCORED=(3,4,5,6,7,8), làm tròn một chữ số thập phân |
| simulate(orders,data) | run→summarize→score; trả weekly và score, không chọn đơn |
| print_costs(weekly) | In holding/shortage/cost tuần, setup và score; chỉ định dạng kết quả |
| read_orders(folder) | Đọc sáu tên file chính thức, so tên không phân biệt hoa thường; lỗi thiếu folder/file gọi sys.exit |
| main() | CLI nhận folder orders và optional --data; đọc đơn, simulate, xử lý OrderError và in kết quả |

Official simulator giả định demand/state đầu vào đã hợp lệ; riêng `check_order` kiểm tra đơn. Simulator riêng validate chặt cả demand/state, không biến missing thành 0.

## Phân tích official benchmark

Module `vn2_benchmark.py` có một hàm `policy(sales,in_stock,master,state)`:

1. Copy sales/flags, đổi header thành datetime, mask sales tại In Stock=False thành NaN trong bản sao nội bộ. Không sửa CSV và không mask số 0 khi In Stock=True.
2. Tính mean sales qua các series cho mỗi ngày, gom theo ISO week number để lấy seasonal mean; chia cho mean của các seasonal mean. Không hardcode seasonal vector. Trên dữ liệu hiện tại nhóm calendar có 52 tuần.
3. Chia sales cho seasonal factor cùng tuần, lấy mean 13 cột tuần cuối của deseasonalized sales theo mỗi series; pandas bỏ qua NaN trong mean. Không phải lấy 13 quan sát nonmissing gần nhất ngoài cửa sổ 13 tuần.
4. Sinh tám tuần forecast tiếp theo bằng date_range periods=10, inclusive='neither', nhân lại seasonal factor tương ứng.
5. Target là tổng forecast bốn tuần đầu. Inventory position = End Inventory + In Transit W+1 + In Transit W+2 trong state cuối tuần trước. Order = max(target−position,0), round(0), cast int. Chính sách dựa vào pipeline nên không đặt lại lượng đã đang về.

`master` là tham số interface nhưng benchmark này không dùng. `MOVING_AVERAGE=13`, `COVERAGE=4` giữ nguyên; không tìm coverage hoặc seasonal factors bằng Official Test. Guard `if __name__=='__main__'` gọi `vn2_play.main([__file__])`, nên chạy trực tiếp benchmark là đường vào replay tương đương, không phải hàm huấn luyện riêng.

## Phân tích từng hàm official replay

Module `vn2_play.py`:

| Hàm | Vai trò |
|---|---|
| load_policy(path) | Tải module Python bằng importlib, thêm thư mục policy vào sys.path, kiểm tra có callable policy; script được execute lúc import, nên chỉ dùng source đã đọc/được cho phép |
| play(policy,data) | Lặp tám tuần; trước k≤6 đọc Sales snapshot k−1, cắt In Stock theo sales.columns, truyền copy sales/flags/master/state cho policy; validate đơn, gọi play_week. Week 7–8 dùng đơn 0. Trả sáu đơn và chín state |
| ordinal(n) | Định dạng thứ hạng 1st/2nd/3rd hoặc nth |
| print_ranking(value) | So điểm với RANKING/TOP_5/BENCHMARK công bố; không thay đổi policy hoặc tối ưu |
| main(argv) | Parse policy/--out/--data, load policy và data, replay, ghi sáu file Orders - policy, in chi phí và thứ hạng |

`play` chỉ cấp dữ liệu đến k−1 dù `load` của evaluator giữ cả test. Sales mới policy nhìn thấy là sales của dataset, không phải Sales được phục vụ dưới policy riêng. Điều này được giữ trong `InventoryEngine.replay` để tương thích nguồn chính thức. Cờ tồn kho dataset khác tồn kho mô phỏng của policy; không suy ra cờ từ state của mình.

## Triển khai riêng và interface policy

- `inventory_state.py`: InventoryState giữ week, on_hand, pipeline{absolute_arrival_week:quantity}, cumulative holding/shortage. Chỉ chứa các Store–Product thực tế. quantity/index/cost validators từ chối missing, nonfinite, âm, fractional units hoặc lệch index; không sửa giá trị.
- `inventory_engine.py`: InventoryConfig kiểm tra cost≥0, lead time nguyên≥0, review period nguyên≥1, horizon/decision/scoring windows. Engine không import hoặc gọi official simulator.
- Decision weeks là 1,1+R,1+2R,…≤last_order_week; tuần khác chỉ chấp nhận đơn 0. Đơn chưa có trong dictionary fixed-orders nghĩa là không đặt ở tuần đó. Lead time 0 nhận ngay trước bán tuần đặt; trường hợp này chỉ là what-if, không phải VN2.
- Pipeline có thể giữ hàng đến ngoài horizon; không nhận sớm, không thu holding và không tự hủy. Nhiều lượng cùng ngày nhận được cộng vào một lịch. Review period chỉ đổi lịch quyết định, không tự đổi lead time hay score_start.
- `step` trả state mới và bảng từng SKU; `run` chạy bộ đơn đã cố định; `replay` gọi InventoryPolicy bằng context as-of. `SimulationResult.weekly/setup_cost/score` không round; chỉ định dạng hoặc đối chiếu với score chính thức mới round như nguồn.
- `inventory_policy.py`: InventoryPolicy là callable nhận PolicyContext và trả Series đơn nguyên không âm, index đúng thứ tự. Context có week, as_of, sales, in_stock, master và bản sao state cuối tuần trước. Không có demand hiện tại/tương lai. Có validation ngày/khóa, copy để tránh sửa live state. Đây là interface, chưa triển khai hay tối ưu policy đề xuất.

Ví dụ sử dụng fixed-orders với dữ liệu đã validate:

```python
initial = InventoryState.from_official(initial_table.set_index(['Store', 'Product']))
result = InventoryEngine().run(initial, demand_by_week, orders_by_week)
# demand_by_week: index Store/Product, columns integer weeks 1..8
# orders_by_week: dictionary week -> Series indexed exactly like initial.index
```

Conservation tuần: `end=previous_end+receipts−served`, `demand=served+lost`. Inventory position cuối tuần = position trước + order mới − served. Không có biến backorder và không dùng lost sales của tuần trước để trừ tồn kho tuần sau.

Mọi cấu hình khác default được gắn `what_if`; hiện chỉ cấu hình mặc định đã được xác minh parity VN2. Không có capacity, expiry, purchase/setup fee, case-pack, MOQ hoặc terminal salvage. Không khẳng định các kịch bản khác đã được kiểm chứng bằng official simulator.

## Adapter, cô lập và xuất đơn

OfficialAdapter yêu cầu `allow_official_test=True`. Nó copy README, ba script và Data byte-identical vào TemporaryDirectory, kiểm tra hash bản copy, rồi import module từ bản copy. Khi thoát, khôi phục sys.path/sys.modules/bytecode flag và kiểm tra reference bất biến. Adapter thay đổi import state ở cấp process; không thiết kế dùng đồng thời giữa nhiều thread.

Benchmark chạy đúng entry point README từ thư mục bản copy bằng venv hiện tại. Flags −B/−E/−s và môi trường bỏ biến PYTHON* ngăn ghi bytecode, tác động PYTHONPATH/PYTHONHOME và user-site. Không dùng −I vì sẽ bỏ script directory khỏi sys.path, phá import vn2_simulate theo thiết kế nguyên bản. Đây là cô lập filesystem/thực thi của tác vụ, không phải sandbox bảo mật, container hoặc dependency environment mới. Không sửa code hoặc file nguồn để chạy.

Exporter `submission.py` kiểm tra template/coverage, reindex **bằng khóa** về đúng thứ tự template, từ chối đơn thiếu/thừa/trùng/âm/thập phân/NaN/inf. Tên cột lượng xuất là Orders, được official check_order chấp nhận. CSV gồm Store,Product,Orders, không xuất index thừa; sáu tên Week 1–6 chính xác. Mặc định từ chối ghi đè. Vector không có index được hiểu đã theo thứ tự template; Series/DataFrame có khóa được kiểm tra trước reindex. Roundtrip đã đọc lại bằng read_orders/check_order và chạy official CLI scorer.

## Ví dụ một sản phẩm tính tay độc lập

Đây là fixture kiểm thử, không thay dữ liệu VN2. Tồn đầu vào 5; hàng đang về 2 vào Week 1 và 3 vào Week 2; đặt 4 trước Week 1, đặt 2 trước Week 3; lead time=2. Holding0,2, shortage1, horizon6, score_start3.

| Week | Đặt | Nhận | Start | Demand | Served | Lost | End | Holding | Shortage |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|1|4|2|7|6|6|0|1|0,2|0|
|2|0|3|4|8|4|4|0|0|4|
|3|2|4|4|3|3|0|1|0,2|0|
|4|0|0|1|2|1|1|0|0|1|
|5|0|2|2|5|2|3|0|0|3|
|6|0|0|0|1|0|1|0|0|1|

Tổng holding0,4, shortage9, tổng9,4; setup4,2, score5,2. Cụ thể Week 3 bán3, tồn1 dù Week 2 đã mất4: bốn nhu cầu mất không trở lại thành backorder. Test cố định toàn bộ giá trị start/receipts/orders/served/lost/end/hai slot transit/cost/cumulative, không tính expected bằng hàm triển khai.

## Kết quả chạy thật và cách kiểm tra

Benchmark setup=913,8 EUR, score=4.334,0 EUR, tổng=5.247,8 EUR, khớp README. Không phát hiện mismatch cần điều chỉnh benchmark. Own setup raw=913,8000000000001, score raw=4.334,0 do biểu diễn floating-point; chỉ hàm official setup/score round một chữ số.

Parity có 4.792 SKU-tuần × 10 trường = 47.920 ô, 0 ô lệch. Sai khác lớn nhất từng ô=0; aggregate tuần lớn nhất≈1,14×10⁻¹³ EUR, dưới abs tolerance1e−9, rtol0. Các đại lượng đơn vị so exact; monetary tolerance chỉ xử lý sai số float. Hai case đơn cố định 0 và 7 đơn vị/SKU/vòng cũng qua parity, không phải policy được chọn/tối ưu bằng test. Không xuất bảng xếp hạng so sánh những case này để ra quyết định nghiên cứu.

Xem `reports/benchmark/BENCHMARK_REPORT.md`, `latest_reproduction.json` và folder run mà pointer trỏ tới: stdout/stderr gốc, orders_original, submission, official_weekly, reproduction manifest, official_states, own_states, own_weekly, parity_by_week_field, parity_summary. Các chi tiết test nằm riêng ở đây; không đưa vào data/processed hoặc notebook/EDA/model selection.

```powershell
.\.venv\Scripts\python.exe scripts/reproduce_benchmark.py
.\.venv\Scripts\python.exe scripts/verify_simulator.py
.\.venv\Scripts\python.exe -m pytest -q --junitxml=reports/benchmark/pytest_results.xml
```

Mỗi reproduction tạo folder mới và giữ các lần cũ; latest là pointer tương đối trong reports/benchmark. Có thể verify một folder cụ thể bằng `--run-dir`. Order hashes và official-copy hashes được kiểm tra trước parity; manifests có hash code/môi trường/thời điểm. Kết quả này chứng minh tái lập benchmark và động học, không chứng minh mô hình đề xuất hoặc forecast tốt. Dừng trước Phase 3.
