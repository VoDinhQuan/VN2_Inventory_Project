# Nghiệm thu Phase 4

Full suite:107pass,0fail,0error,0skip; XML tại pytest_results.xml.15testmới bao gồm4methods future perturbation, preprocessing, inference/scaling invariance, target cutoff/alignment, no-new-flags và train/inference equality. Lần đầu15testfaildo pandas bool từ chối gán NA, đã sửa dtype normalize, sau đó15/15 và107/107đạt.

Smoke trên lịch sử thật: mỗi method3.594training rows(2origins×599×3horizons),1.797inference rows(599×3),48input columns. Raw/weight effective missing0; mask10.517; historical imputed3.730 và effective missing6.787. Không có donor thì không bịa giá trị. Không chạy model; chưa có accuracy/cost để so phương án.

summary.json ghi input/audit/code/artifact hashes; checksum raw/reference và historical input đã đối chiếu lại sau chạy, khớp Phase1. Không có dữ liệu test trong smoke. Bộ regression cũ giữ kiểm chứng benchmark cố định, không dùng kết quả đó chọn phương án Phase4. Không có lỗi test tồn tại; chưa tối ưu runtime. Xem docs/STOCKOUT_METHODOLOGY.md và FEATURE_DICTIONARY.md.
