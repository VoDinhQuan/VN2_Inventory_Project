# Phase 13 — Independent Project Audit

Ngày 01/12/2026. Chỉ kiểm toán và chuẩn bị thiết kế V2; dừng tại Acceptance Gate trước Phase 14. Tên đề tài theo yêu cầu mới: **ỨNG DỤNG HỌC MÁY TRONG DỰ BÁO NHU CẦU VÀ TỐI ƯU HÓA CHÍNH SÁCH HÀNG TỒN KHO NGÀNH BÁN LẺ: NGHIÊN CỨU THỰC NGHIỆM TRÊN BỘ DỮ LIỆU VN2**. Bản thảo V1 vẫn giữ nguyên; đồng bộ bản V2 ở Phase 20.

## Mốc và phạm vi

- V1 baseline: commit `4083d592b0efb1a8741c2831eaef6be66b7e1a00`, nhánh main; commit này bổ sung reference/notebooks/reports và .gitignore, không đổi source nghiên cứu so với Phase 12.
- Local tag `v1-freeze-20261201`; nhánh làm việc `v2/phase13-independent-audit`. Không force/push/publication.
- `reports/phase13/baseline_snapshot.json` chứa hashes của 1.051 tệp V1; bản ZIP cục bộ gồm cả ignored business assets/DB, không gồm venv/cache/sandbox QA cũ. Không thay source/model/results/DB V1.
- Chỉ thêm tài liệu và mã hỗ trợ audit trong `reports/phase13/`; cập nhật status/changelog là ngoại lệ tài liệu có ghi nhận. Không triển khai thuật toán V2 trong phase này.

## Trình tự

1. Inspect Git/files/resources, snapshot và kiểm CRC/SHA; rà quy tắc skill Streamlit cho audit UI.
2. Đọc/static inventory src/scripts/config/tests/dashboard/database/docs/notebooks/reports/results/models/reference; kiểm chứng schema/data/protocol/metadata và vị trí source của từng finding.
3. Chạy worker QA read-only, full pytest và dashboard smoke, tách toàn bộ output mới vào phase13. Không gọi main runner cũ vì nó cập nhật con trỏ QA V1; không chạy lại trainer/optimization hoặc quyết định Official Test.
4. Reproduce targeted contracts (ignored knobs, missing ADI, constant CatBoost, journal bypass) bằng fixtures isolated có nhãn synthetic unit probes, không tạo dữ liệu thay VN2 hoặc thí nghiệm V2.
5. Lập finding register Critical/High/Medium/Low, positive controls và coverage 25 nhóm; phân biệt code defects, research gaps và deployment limitations.
6. Viết V2 research plan/protocol/acceptance/roadmap, budget theo phần cứng, temporal inner/outer gates và service feasibility. Tất cả V2 metrics để pending; chưa phê duyệt Phase 14.
7. So hashes cuối, kiểm đủ deliverables và đánh giá PASS/PARTIAL/FAIL có điều kiện; cập nhật trạng thái rồi dừng.

## Nghiệm thu Phase 13

Đủ7đầu ra bắt buộc; findings có file/line/evidence/reproduce/impact/fix/acceptance; số tests thực/XML và failures/skips được báo; raw/model/DB/config/source/canonical results không đổi; V1 có snapshot có thể khôi phục. Không còn Critical chưa được đánh giá; High còn mở phải có containment/owner phase/gate. Không gán PASS cho V2 methods chưa làm hoặc cam kết ML thắng/đạt fill target. Không sang Phase 14 cho đến khi người dùng kiểm tra Acceptance Gate.
