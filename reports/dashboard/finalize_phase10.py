"""Build the Vietnamese Phase10 report from actual tests/runtime/browser evidence."""
from pathlib import Path
import json
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[2]
folder=ROOT/'reports/dashboard'
agent=json.loads((folder/'agent_smoke.json').read_text(encoding='utf-8'))
browser=json.loads((folder/'browser/checks.json').read_text(encoding='utf-8'))
integrity=json.loads((folder/'input_integrity.json').read_text(encoding='utf-8'))
suite=ET.parse(folder/'full_tests.xml').getroot().find('testsuite')
assert suite is not None and int(suite.attrib['tests'])==203
assert all(int(suite.attrib.get(k,0))==0 for k in ['failures','errors','skipped'])
assert agent['status']==browser['status']==integrity['status']=='passed'
assert len(browser['desktop'])==12 and len(agent['downloads_verified'])==6
assert 'Success: no issues found in 25 source files' in (folder/'typecheck.txt').read_text()
runtime=sum(r['seconds'] for r in agent['checks'])
text=f'''# Phase 10 — Báo cáo nghiệm thu Streamlit Decision Support System

Ngày 28/11/2026 (Asia/Saigon). Đã hoàn thành ứng dụng **Retail Inventory Intelligence – VN2 Decision Support System** trong phạm vi local/research và dừng trước Phase11.

## 1. Chức năng đã triển khai thật

12 trang tiếng Việt: Tổng quan, Khám phá dữ liệu, Chất lượng, Phân tích nhu cầu, Dự báo, Quản lý tồn kho, Đề xuất đặt hàng, Mô phỏng/tối ưu chính sách, So sánh mô hình, What-if, Giải thích mô hình, Xuất báo cáo/giới thiệu. Điều hướng sidebar, native theme navy/trắng/xám/xanh lá, Plotly tương tác, đơn vị/help KPI, loading/empty/error states. Không dùng random data hoặc hardcoded experiment metrics.

Shared run/store/product/date filters có session persistence; product choices chỉ những cặp thực, không Cartesian product. Costs intersect score window; history/segmentation không lấy test; origin picker có giao với target/decision dates. Global feature importance/SHAP ghi rõ là toàn model/sample, không tự gán cho SKU đang lọc.

Ứng dụng đọc SQLite bằng connection read-only riêng mỗi query; cache_data TTL900giây, max entries theo nguồn, có revision key. UI tách khỏi data/query/decision/scenario services. Model weights không fit khi đổi bộ lọc. Cached resource/lock chỉ cho frozen quantile inference cần thiết ở EXP08N; checksum kiểm tra trước load. Phần lớn forecast dùng artifacts đã lưu, không bịa forecast origin mới hoặc khoảng phân vị chưa có.

Entry `dashboard/app.py`; scripts trang ở `dashboard/pages/views/` để giữ thư mục pages theo yêu cầu và tránh legacy auto-discovery. `dashboard/components`, `services`, `styles`, `utils`, `.streamlit/config.toml` và [USER_MANUAL.md](USER_MANUAL.md) đã tạo. Native theming thay cho CSS selector nội bộ. Runtime Streamlit1.67.0/Plotly7.2.0 giữ nguyên; thêm mypy2.4.1 để kiểm tra type, snapshot môi trường mới `requirements-phase10-lock.txt`, không sửa locks các phase trước.

## 2. Tính đúng dữ liệu và quyết định

KPI tại bộ lọc mặc định tính trực tiếp từ DB: 67 stores, 297 products, 599 pairs; official benchmark score4.334,0EUR gồm holding3.256,0/shortage1.078,0; fill89,7490%, lost1.078 đơn vị. Các số này được kiểm chứng trong tests, không đặt literal trong logic dashboard. Thay run/Store/Product/ngày thực sự tính lại số liệu; reduction so benchmark cùng scope; fill = tổng served/tổng demand, không lấy trung bình tỷ lệ từng SKU.

Forecast page có history, H1–H3, actual hậu kiểm, quantile nếu có, metric và feature importance. Actual sau origin không dùng dựng quyết định. Các cảnh báo rõ: sales quan sát khác latent demand; False flag không cho biết cầu mất; importance/SHAP không nhân quả; imputation không phục hồi chắc chắn true demand.

Order trace dùng on-hand/pipeline và forecast as-of, tính projected inventory/target/rounding, rồi **đối chiếu từng SKU với submission đã lưu**. Đã test8experiment ×2origins (Week0 và Week5), bao gồm native benchmark, scaled LightGBM, safety, projected/WOS, quantile và frozen-flags branch. Full VN2 CSV luôn đúng `Store,Product,Orders` và template ordering, giữ đủ599cặp khi UI chỉ lọc một SKU. Mọi đơn và inventory trên app ghi nhãn simulated, không gửi nhà cung cấp hoặc hiển thị như warehouse realtime.

What-if chạy thật historical MA26 với holding/shortage/L1–3/safety/coverage/quantile/policy controls; empirical past26week uncertainty, warm-up26tuần thích hợp lead time. So baseline và candidate cùng demand/rule warm-up, báo terminal pipeline và giới hạn; các policy chỉ dùng knobs có hiệu lực như manual. MA26 cho phép horizon dài hơn3; không giả ML H4 hoặc calibrated ML intervals. Finite grid5candidate historical hoạt động, không global optimum và không sửa official policies. What-if ZIP riêng có scope historical_what_if_not_official; không ghi đè experiment results.

## 3. Kiểm thử và chạy server thực tế

**Full pytest: 203 passed, 0 failed, 0 skipped**, 3 deprecation warnings cũ (Pandas categorical và LightGBM eval_set). JUnit suite time {float(suite.attrib['time']):.2f} giây. Có160test trước và43test dashboard:26data/services +17AppTest. Bao gồm metric arithmetic độc lập, weighted fill, full-template CSV/subset rejection, ZIP provenance, policy projection tính tay, cost changes, lead-time warm-up, future perturbation, missing/fractional rejection, 12pages, shared filters/run/date, empty/error states, form/grid/checksum buttons và stale-scope state.

Mypy: **25 source files, no issues** với `--ignore-missing-imports --follow-imports=silent --explicit-package-bases`; không tuyên bố strict whole-repository type coverage của các package ngoài dashboard. File typecheck.txt lưu output thật.

Real Streamlit server chạy localhost8765 với Agent API chỉ bật qua CLI để test, **không bật trong config**. Đã đọc OpenAPI của runtime1.67 và kiểm tra **{agent['checks_count']} interactions**: cả12trang, giữ store/product/model/date qua page switches, What-if thực, finite grid thực, checksum scan và exports. Tổng thời gian các request ghi lại khoảng {runtime:.2f}giây; cache/server warmed và kiểm thử khác có thể chạy đồng thời, không là production latency SLA.

Đã tải qua HTTP200 **6 payloads** (VN2 CSV, What-if ZIP, report ZIP, provenance JSON, manual và JSON sau đổi model/date). CSV có599rows, đủ đúng keys/quantity. SHA-256 CSV là `{agent['downloads_verified'][0]['sha256']}`, trùng file Week1EXP01gốc. Export JSON còn được assert store61/product124, runEXP03 và date filter sau chuyển trang, tránh test chỉ thấy widget mà không kiểm tra đúng scope.

## 4. Kiểm tra trình duyệt và trực quan

Đã chạy **Chrome local headless thật**, profile tạm riêng, qua local CDP; không dùng profile/cookies cá nhân. Kiểm tra12desktop routes, heading/error state và số Plotly chart phải mount, chờ page-complete để tránh chụp skeleton. Tạo **13 screenshots**:12desktop1512×1100 và overview mobile390×844. Không quan sát runtime JS exceptions qua CDP; mobile document width{browser['mobile']['width']} ≤ viewport{browser['mobile']['viewport']}.

Đã xem trực tiếp ảnh Tổng quan desktop/mobile, Dự báo, Đề xuất và What-if bằng công cụ xem ảnh; kiểm tra bố cục/card/units/labels và mobile stacking. Các desktop routes còn lại có DOM/runtime checks và screenshots. Đây không phải exhaustive cross-browser/mobile/user acceptance hoặc audit accessibility toàn diện.

![Tổng quan desktop](../reports/dashboard/browser/overview_desktop.png)

![Tổng quan mobile](../reports/dashboard/browser/overview_mobile.png)

![Đề xuất đặt hàng](../reports/dashboard/browser/orders_desktop.png)

Các ảnh và metadata kiểm tra tại `reports/dashboard/browser/`; `visual_review.json` phân biệt phần đã xem ảnh và phần được test tự động. Không chỉ dựa AppTest/Agent API để tự nhận đã kiểm tra trực quan.

## 5. Lỗi phát hiện và điều chỉnh trong phát triển

- Legacy pages/*.py có thể chạy child trực tiếp khi rerun, làm mất entrypoint/header/shared filters. Chuyển vào pages/views và explicit navigation; tests nay assert title lẫn filter keys sau mỗi lần chuyển. Development failure XML được giữ dưới tên development_navigation_failure.xml, không trình bày như kết quả cuối.
- Kiểm thử server/export phát hiện store selection có thể reset qua navigation dù smoke render ban đầu không lỗi. Thêm persist_state=session cho bốn global widgets; verify lại native HTTP snapshots và export metadata, không chỉ các assertions AppTest. Khởi động lại test server để kiểm tra cold-loaded code/config.
- Sửa nhãn Plotly/units/date và tránh chụp lúc dữ liệu chưa render. Không thay model/data để sửa UI. Parameters What-if rates hiển thị khác cost aggregate, tránh nhầm EUR với EUR/đv-tuần.
- Development log có **Windows Proactor ConnectionResetError WinError10054** khi browser đóng connection; đây là transport disconnect, không phải lỗi arithmetic/model. Giữ development logs, phân loại riêng trong smoke script; không che app exceptions. Server/Agent/health vẫn hoạt động sau đó. Không tự sửa thư viện Streamlit/asyncio để giấu warning. Log cuối và những log phát triển đều lưu local.

## 6. Bảo toàn dữ liệu và giới hạn

DB SHA-256 `{integrity['database_sha256']}` khớp snapshot Phase9. Reference, original frozen sources/models và manifest Phase8 không đổi sau dashboard/tests. SQLite không có app write; reports/downloads/scenario caches không làm thay official results. Không train/recalibrate/tune trên Official Test, không gọi app replay là test độc lập mới.

Phạm vi local một người dùng, server bind127.0.0.1; chưa có auth/RBAC, public hosting, ERP/payment/customer/realtime feeds/real purchase order workflow. UI catalogue so sánh16official experiments đã lưu; các historical analyses/scenarios có scope riêng. Quantile artifacts không có ở run nào thì không dựng giả; EXP08N tái inference chỉ để giải thích đơn, có cache và parity guard. Test mobile chỉ overview, chưa đo full load/concurrency/HA hoặc SLA production. Đổi source snapshot nên restart để cache/resource không trộn versions.

## 7. Lệnh chạy và bàn giao

```powershell
.venv\\Scripts\\python.exe -m streamlit run dashboard/app.py
```

Mở URL Streamlit hiển thị, mặc định http://127.0.0.1:8501. Server8765/AgentAPI và Chrome kiểm thử được dừng sau nghiệm thu; không để API kiểm thử bật mặc định. Hướng dẫn từng trang, điều kiện dữ liệu, công thức KPI, cache/errors và What-if tại [USER_MANUAL.md](USER_MANUAL.md). Dừng Phase10, chưa chuyển Phase11.
'''
(ROOT/'docs/PHASE10_REPORT.md').write_text(text,encoding='utf-8')
print('Wrote Phase10 report from actual JUnit, agent/download, Chrome and integrity evidence.')
