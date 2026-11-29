# Đóng góp và giới hạn của đồ án

## Ma trận phân biệt quyền tác giả và kết quả

| Thành phần | Vai trò của nguồn bên ngoài | Công việc thực hiện trong đồ án | Giới hạn kết luận |
|---|---|---|---|
| Dataset/rule VN2 | SupChains cung cấp dữ liệu/source/rule | Audit, wide→long, split/as-of, checksum và dictionary | Không tạo dataset hoặc biết danh tính retailer |
| Benchmark | Official seasonal MA13/coverage 4 | Tái lập nguyên bản, đối chiếu {{EXP01.score}} EUR | Không nhận benchmark là policy mới |
| Baselines/boosting | Thuật toán có trước, thư viện LGBM/CatBoost | Implementbaseline, globalH1–H3, protocol, artifacts | Không tuyên bố thuật toán lõi mới hoặc best possible HPO |
| Winner report | Tham khảo global/scaling/stockout/projection | Tự thiết kế/thử các biến thể, không copy bài | Không tái lập nguyên winner hoặc nhận score winner |
| Simulator/policies | Rulecanonical VN2, lý thuyết order-up-to/newsvendor | Engine riêng, pipeline, oracle/parity, finitegrid, trace | Không global optimum/Monte Carlo đã chạy |
| Hệ thống | Streamlit/Plotly/SQLite là công nghệ có sẵn | DB context/constraint, DSS12 trang, What-if/explain/export | LocalresearchDSS, không ERP/SLA/auth giả |
| QA/reproducibility | Phương pháp test/oracle/hash đã có trong kỹ thuật | {{qa.tests}} tests, perturbation, DB reconcile, clean retrain | Chưa CVE/pentest, crossplatform/bare cloneproof |

Nguồn đối chiếu: bibliography luận văn, source inventory, manifest và reports/qa. Bảng này phân biệt ý tưởng có trước với công việc hiện thực/tích hợp; không coi việc ghép công cụ là bằng chứng novelty toàn cầu.

## Đóng góp có bằng chứng

Đóng góp về dữ liệu là giữ đúng cặp thực tế và thời gian, phân biệt nguồn với simulated/generated, không thaymissing bằng zero. Đóng góp về thực nghiệm là đánh giá cả forecast và inventory trên scope rõ, báo honestfailure/trade-off. Đóng góp về kỹ thuật là simulator có manual oracle/parity và decision trace, DB có run/model/policy context, DSS dùng artifacts thật. Đóng góp về khả năng kiểm tra là evidencechain, regressions và clean venv historicalretraining.

Kết quả nổi bật trong tập Official đã khóa là Croston cost {{EXP03.score}} EUR, giảm {{EXP03.cost_reduction}}%, nhưng fill giảm {{delta.fill}} điểm phần trăm. Nó là quan sát có điều kiện, theo đơn giá VN2, không phải lợi ích thực tế mọi mặt. CatBoost MAE tốt nhất trên historical không dẫn đến Official cost tốt nhất.

## Những điều không nhận là thành tựu đã hoàn thành

- Không chứng minh recovered latent demand hoặc causal impact của masking/scaling.
- Không triển khaiMonte Carlo, ERP, đơn thương mại thật, login/RBAC hoặc production deployment.
- Không chứng minh test chưa từng quan sát, significance/global optimum hay khả năng đại diện ngành.
- Không coi code/tests của weighting/imputation là bằng chứng model đã được đánh giá toàn bộ.
- Không nhận mẫu trường, thông tin cá nhân, slide PPTX/PDF đã dàn trang hoặc diễn tập thời gian tự nhiên là đã có.

Xem `KNOWN_LIMITATIONS.md` cho lỗi/contract còn lại. Khi bảo vệ nên nói “em hiện thực và kiểm chứng…” thay vì “em phát minh…” đối với phương pháp tham khảo.
