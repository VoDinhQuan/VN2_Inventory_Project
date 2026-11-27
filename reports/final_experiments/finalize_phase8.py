"""Post-run integrity checks and descriptive report; never trains or changes decisions."""
from pathlib import Path
import sys, json, hashlib, shutil
import xml.etree.ElementTree as ET
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src.experiment_tracking import verify_frozen
from src.data_audit import sha256

RUN = '20261127T195727_7863611b'
p = ROOT / 'results/official_test' / RUN
old = ROOT / 'results/official_test/20261127T195213_368dcc4b'
out = ROOT / 'reports/final_experiments' / RUN
out.mkdir(exist_ok=True)
m = verify_frozen(p)
assert all(sha256(ROOT/k)==v for k,v in m['preflight']['source_hashes'].items())
assert all(sha256(ROOT/k)==v for k,v in m['selection_evidence'].items())
suite=ET.parse(p/'preflight_tests.xml').getroot().find('testsuite')
assert suite is not None
test_count=int(suite.attrib['tests'])
assert test_count==142 and all(int(suite.attrib.get(k,0))==0 for k in ['failures','errors','skipped'])
events = [json.loads(s) for s in (p/'events.jsonl').read_text(encoding='utf-8').splitlines()]
previous = '0'*64
for event in events:
    body = dict(event)
    digest = body.pop('hash')
    assert body['previous_hash'] == previous
    assert hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode()).hexdigest() == digest
    previous = digest
for week in range(1,9):
    decision, reveal = events[2*(week-1):2*week]
    assert (decision['event'], decision['week']) == ('decisions_committed',week)
    assert (reveal['event'], reveal['week']) == ('week_revealed_and_simulated',week)
    assert decision['time'] <= reveal['time']
    assert len(decision['order_hashes']) == (16 if week <= 6 else 0)
    for exp, digest in decision['order_hashes'].items():
        file = list((p/'orders'/exp).glob(f'Week {week} - *.csv'))
        assert len(file)==1 and sha256(file[0])==digest
paths = pd.read_parquet(p/'inventory_paths.parquet')
forecast = pd.read_parquet(p/'forecasts.parquet')
actual = pd.read_parquet(p/'revealed_actuals.parquet')
quantiles = pd.read_parquet(p/'quantiles.parquet')
assert (len(paths),len(forecast),len(actual),len(quantiles)) == (76672,172512,4792,32346)
assert paths.groupby(['experiment','Week']).size().eq(599).all()
assert not paths.duplicated(['experiment','Store','Product','Week']).any()
for col in ['Orders','Receipts','Start Inventory','Sales','Missed Sales','End Inventory']:
    assert (paths[col]>=0).all() and np.equal(paths[col],np.floor(paths[col])).all()
assert (paths['Start Inventory']-paths['Sales']).eq(paths['End Inventory']).all()
assert paths.loc[paths.Week>=7,'Orders'].eq(0).all()
paths['demand_check'] = paths.Sales+paths['Missed Sales']
assert paths.groupby(['Store','Product','Week']).demand_check.nunique().eq(1).all()
ordered = paths.sort_values(['experiment','Store','Product','Week'])
receipts = ordered.groupby(['experiment','Store','Product']).Orders.shift(2)
assert ordered.loc[ordered.Week>=3,'Receipts'].eq(receipts[ordered.Week>=3]).all()
previous_end=ordered.groupby(['experiment','Store','Product'])['End Inventory'].shift(1)
assert ordered.loc[ordered.Week>=2,'Start Inventory'].eq((previous_end+ordered.Receipts)[ordered.Week>=2]).all()
assert np.minimum(paths['Start Inventory'],paths.demand_check).eq(paths.Sales).all()
assert np.isfinite(forecast.prediction).all() and forecast.prediction.ge(0).all()
assert (pd.to_datetime(forecast.target_week)-pd.to_datetime(forecast.origin)).dt.days.eq(forecast.horizon*7).all()
assert forecast.groupby(['experiment','origin','horizon']).size().eq(599).all()
comparison = pd.read_csv(p/'comparison.csv').set_index('experiment')
scored = paths[paths.Week>=3]
cost = scored.groupby('experiment').agg(holding=('End Inventory','sum'),shortage=('Missed Sales','sum'))
assert np.allclose((cost.holding*.2+cost.shortage).reindex(comparison.index),comparison.score,rtol=0,atol=1e-9)
setup = paths[paths.Week<=2].groupby('experiment').apply(lambda d: .2*d['End Inventory'].sum()+d['Missed Sales'].sum(),include_groups=False)
assert np.allclose(setup,913.8,rtol=0,atol=1e-9)
assert np.isclose(comparison.loc['EXP01','score'],4334,rtol=0,atol=1e-9)
parity = pd.read_csv(p/'official_parity.csv')
assert len(parity)==16 and parity.passed.all() and parity.mismatched_cells.eq(0).all()
assert sha256(p/'preflight_tests.xml')==m['preflight']['test_xml_sha256']
oldm=json.loads((old/'manifest.json').read_text(encoding='utf-8'))
assert m['models']==oldm['models'] and m['config']==oldm['config']
unchanged=[]
for file in (old/'orders').rglob('*.csv'):
    rel=file.relative_to(old)
    if rel.parts[1]=='EXP08N':
        continue
    assert sha256(file)==sha256(p/rel)
    unchanged.append(rel.as_posix())
assert len(unchanged)==54 and not (old/'comparison.csv').exists()
correction={'aborted_run':old.name,'corrected_run':RUN,'reason':'EXP08N quantile branch flags route corrected; model/config unchanged',
            'primary_orders_compared':len(unchanged),'all_identical':True,'files':unchanged,
            'models_identical':True,'config_identical':True,'old_comparison_not_created':True,
            'exposure':'Old run revealed Weeks 1–3; partial Week4 decisions retained. Not an unseen independent rerun.'}
(p/'technical_correction_audit.json').write_text(json.dumps(correction,ensure_ascii=False,indent=2),encoding='utf-8')
sku=pd.read_csv(p/'sku_metrics.csv')
effect=sku.groupby('experiment').cost_difference.agg(n='size',improved=lambda s:int((s < -1e-9).sum()),
        tied=lambda s:int((s.abs()<=1e-9).sum()),worse=lambda s:int((s>1e-9).sum()))
effect.to_csv(p/'sku_effect_counts.csv')
worst=sku[sku.experiment.isin(['EXP03','EXP06S','EXP06','EXP08'])].sort_values('cost_difference',ascending=False).groupby('experiment').head(5)
worst.to_csv(p/'failure_cases.csv',index=False)
validation={'status':'passed','frozen_manifest_verified':True,'git_commit':m['git_commit'],
    'manifest_sha256':sha256(p/'manifest.json'),'raw_model_source_hashes_unchanged':True,
    'journal_events':len(events),'decision_reveal_pairs':8,'order_files_verified':96,
    'inventory_rows':len(paths),'forecast_rows':len(forecast),'actual_rows':len(actual),'quantile_rows':len(quantiles),
    'series':599,'experiments':16,'parity_passed':16,'max_quantity_difference':float(parity.max_abs_diff.max()),
    'max_weekly_cost_difference':float(parity.weekly_max_abs_diff.max()),
    'tests_passed':test_count,'conservation_nonnegative_integer_leadtime_and_cost_checks':True,
    'old_primary_orders_identical':54,'quantile_crossings_before_repair':sum(e.get('quantile_crossing_before_repair',0) or 0 for e in events)}
(out/'VALIDATION.json').write_text(json.dumps(validation,ensure_ascii=False,indent=2),encoding='utf-8')

for source,dest in [('phase8_run.tmp',old/'driver_stdout.txt'),('phase8_corrected_run.tmp',p/'driver_stdout.txt'),
                    ('phase8_preflight.tmp',ROOT/'reports/final_experiments/preflight_initial_stdout.txt'),
                    ('phase8_preflight_final.tmp',ROOT/'reports/final_experiments/preflight_snapshot_stdout.txt'),
                    ('phase8_preflight_corrected.tmp',ROOT/'reports/final_experiments/preflight_corrected_stdout.txt')]:
    file=ROOT/source
    if file.exists():
        assert not dest.exists()
        shutil.move(str(file),str(dest))

def table(df):
    """Markdown without optional tabulate dependency."""
    columns=list(df.columns)
    def fmt(x):
        if isinstance(x,(float,np.floating)):return f'{x:.4f}'
        return str(x)
    return '| '+' | '.join(columns)+' |\n| '+' | '.join(['---']*len(columns))+' |\n'+ '\n'.join('| '+' | '.join(fmt(x) for x in row)+' |' for row in df.itertuples(index=False,name=None))

compare=comparison.reset_index()[['experiment','forecast_model','policy','score','holding_cost','shortage_cost','fill_rate','cost_reduction','MAE']].copy()
compare['fill_rate']*=100; compare['cost_reduction']*=100
compare.columns=['EXP','Forecast','Policy','Cost EUR','Holding EUR','Shortage EUR','Fill %','Giảm cost %','MAE đơn vị']
horizon=pd.read_csv(p/'forecast_metrics_horizon.csv')
selected=horizon[horizon.model.isin(['EXP01','EXP03','EXP05MS','EXP06S'])][['model','horizon','n','MAE','RMSE','WAPE','Bias','MASE']]
ablation=pd.read_csv(ROOT/'results/ablation'/RUN/'official_ablation.csv')
stability=pd.read_csv(ROOT/'results/ablation'/RUN/'stability_summary.csv')
lead=pd.read_csv(ROOT/'results/sensitivity'/RUN/'lead_time_sensitivity.csv')
runtime=json.loads((p/'stage_runtime.json').read_text())
correlation=json.loads((p/'error_cost_correlation.json').read_text())
weekly=pd.read_csv(p/'weekly_costs.csv')
week_table=weekly.pivot(index='experiment',columns='Week',values='Cost').reset_index()
week_table.columns=['EXP']+[f'Week {w} EUR' for w in range(1,9)]
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(12,5))
ax.bar(comparison.index,comparison.cost_reduction*100,label='So với EXP01')
ax.axhline(0,color='black',lw=.8); ax.tick_params(axis='x',rotation=50)
ax.set(title='Mức giảm chi phí — Week 3–8',xlabel='Experiment đã khóa',ylabel='% giảm cost; âm là tăng cost')
ax.legend();fig.tight_layout();fig.savefig(out/'cost_reduction.png');plt.close(fig)
fig,ax=plt.subplots(figsize=(10,5))
for exp in ['EXP03','EXP06S','EXP06','EXP08']:
    v=sku.loc[sku.experiment.eq(exp),'cost_difference'].sort_values().to_numpy()
    ax.plot(v,np.arange(1,len(v)+1)/len(v)*100,label=exp)
ax.axvline(0,color='black',lw=.8)
ax.set(title='Phân phối chênh chi phí trên đủ 599 SKU',xlabel='Cost policy − benchmark (EUR/SKU, Week 3–8)',ylabel='% SKU tích lũy')
ax.legend();fig.tight_layout();fig.savefig(out/'sku_cost_distribution.png');plt.close(fig)
fig,ax=plt.subplots(figsize=(10,5))
ax.barh(list(runtime),list(runtime.values()),label='Wallclock run hoàn chỉnh')
ax.set(title='Thời gian thực thi từng giai đoạn',xlabel='Giây; không gồm training/preflight/lần chạy dở',ylabel='Stage')
ax.legend();fig.tight_layout();fig.savefig(out/'runtime.png');plt.close(fig)
report=f'''# Phase 8 — Kết quả thực nghiệm và đánh giá khoa học

Ngày hoàn tất: 27/11/2026 (Asia/Saigon). Run chính: `{RUN}`. Đây là kết quả chạy thật trên toàn bộ 599 cặp Store–Product, giữ cả các chuỗi khó dự báo. Không huấn luyện lại hay điều chỉnh tham số sau khi xem score. Dừng tại Phase 8.

## 1. Đóng băng và tính truy vết

Protocol trước chạy: [PHASE8_PROTOCOL.md](PHASE8_PROTOCOL.md); cấu hình: [final.yaml](../configs/experiments/final.yaml). Git snapshot `{m['git_commit']}`, seed 2026; manifest SHA-256 `{sha256(p/'manifest.json')}`. Manifest ghi môi trường, Git dirty state, checksum toàn bộ reference, source/config, 33 final model artifacts và bằng chứng lựa chọn tham số. Code/model/raw hash được kiểm tra lại sau chạy, không đổi. Các file đầu ra ngoài Git được nhận diện bằng manifest và nhật ký, không ngụ ý mọi file nhị phân đã được commit.

Model params được chọn bằng inner rolling trong 117 tuần đầu (Phase 6); policy coverage/safety/quantile bằng historical tuning (Phase 7). MA26 và Croston/SBA alpha 0,1 có bằng chứng validation Phase 5. Final ML weights fit toàn bộ 157 tuần lịch sử trước test, giữ cố định; chỉ cập nhật feature từ tuần đã reveal. Scale trailing mean là phép tính causal đã khóa. Không chọn lại cấu hình bằng Official Test.

Danh sách điều chỉnh trước quan sát kết quả: thêm SBA, scaling variants, CatBoost mask+scale, projected/WOS và đối chứng thiếu cờ để đối chiếu công bằng. EXP07 giữ safety factor 0 do validation chọn, nên trùng EXP06. EXP08 là **hybrid**: masked point forecast cho projection và raw LightGBM quantiles; không phải mô hình quantile stockout-aware đã huấn luyện mới. Không chạy EXP09 vì Monte Carlo chưa được triển khai/kiểm thử; không tạo kết quả thay thế.

**Công khai lần sửa kỹ thuật:** run `20261127T195213_368dcc4b` bị dừng sau khi reveal Week 1–3, có một phần đơn Week 4. Nhánh quantile EXP08N chưa che cờ mới dù point branch đã che. Chưa tạo/xem bảng score khi phát hiện. Sửa route/cache, thêm regression test, chạy preflight rồi tạo commit/manifest mới; không đổi model hoặc hyperparameters. Giữ nguyên run cũ. Đối chiếu 54 file đơn primary đã ghi (ngoại trừ EXP08N): tất cả giống run mới; checksum model và config giống nhau. Xem [technical_correction_audit.json](../results/official_test/{RUN}/technical_correction_audit.json). Do lần chạy dở này và audit/benchmark/parity các phase trước đã tiếp xúc dữ liệu test, **không gọi lần chạy cuối là một kiểm thử chưa từng phơi lộ hoàn toàn**. Không có lựa chọn mô hình dựa trên test.

## 2. Kiểm chứng trước và sau chạy

Preflight: **142 tests pass**, 3 deprecation warnings đã biết, không failure/skip. Bao gồm future perturbation, cutoff/target alignment, train–inference consistency, stock flags unavailable, schema/integrity và simulator. XML được hash trước freeze và kiểm tra lại. [VALIDATION.json](../reports/final_experiments/{RUN}/VALIDATION.json) ghi kiểm tra sau chạy.

Nhật ký 8 cặp decisions-committed → reveal được xác minh hash-chain, 96 file đơn (16 × 6) khớp hash; Week 7–8 đơn bằng 0. Tất cả 16 bộ đơn khớp official simulator theo SKU/tuần: **0 ô lệch**, max quantity difference 0; sai số tổng hợp tuần tối đa {parity.weekly_max_abs_diff.max():.3g} EUR < tolerance 1e-9. Đã kiểm tra hàng đến sau 2 tuần, cân bằng kho, demand chung, số nguyên không âm, đủ 599 cặp, không backorder.

Xuất 76.672 inventory rows; 172.512 point forecast rows; 4.792 actual rows; 32.346 quantile rows. Tất cả forecast hữu hạn, không âm; mỗi experiment 10.782 dự báo, mỗi horizon 3.594. Support chung bằng support đầy đủ; không loại SKU để cải thiện metric. Raw sales là doanh số quan sát, được VN2 dùng làm demand của simulator; không đồng nhất với nhu cầu tiềm ẩn thực tế.

## 3. Quy trình tuần và thước đo

Tuần 1–6: dùng sales/flags đã biết đến tuần trước → dự báo H1/H2/H3 → tính đơn từ on-hand/pipeline → ghi file/hash tất cả experiment → mới đọc sales/flags tuần hiện tại → nhận hàng đến hạn, bán, ghi lost sales và tồn cuối. Tuần 7–8 chỉ nhận/bán, không đặt. Lead time 2, review period 1. Dùng official initial state chung, không warm-up giả cho Official Test.

Primary score = Σ(0,2 × tồn cuối + 1 × lost sales), **Week 3–8**. Week 1–2 setup = **913,8 EUR** cho mọi experiment, báo riêng; benchmark cả 8 tuần = 5.247,8 EUR. Fill rate = tổng served / tổng demand trong Week 3–8, average inventory tính theo SKU-week. Demand score là 10.516 đơn vị; cả 8 tuần 13.970. Không cộng `actual_sum` của các horizon thành nhu cầu độc lập vì target lặp qua origin/horizon.

MAE = mean|y−ŷ|; RMSE = sqrt(mean(y−ŷ)²); WAPE = Σ|y−ŷ|/Σy; Bias = mean(ŷ−y). MASE dùng mean absolute first-difference của lịch sử trước test làm mẫu số, chỉ tính khi hợp lệ. Forecast metric lấy 6 origins × H1–H3: H1 target Week 1–6, H2 Week 2–7, H3 Week 3–8; do đó forecast pooled và score không cùng phạm vi tuần hoàn toàn. Quantile loss ρq(u)=max(qu,(q−1)u), coverage=P(y≤q̂). Các thước đo đã ghi trước test; không recalibrate sau quan sát.

## 4. Bảng so sánh toàn bộ experiment

Các cột cost/holding/shortage đều thuộc Week 3–8; giảm cost dương là tốt hơn EXP01. Fill thể hiện phần trăm nhu cầu được phục vụ.

{table(compare)}

**Croston + Order-up-to có cost thấp nhất trong tập đã khóa:** 4.012,4 EUR, giảm 321,6 EUR (7,4204%) so benchmark 4.334,0 EUR. Holding giảm 1.316,6 EUR nhưng shortage tăng 995 EUR; fill giảm từ 89,7490% xuống 80,2872% (−9,4618 điểm phần trăm). Đây là đánh đổi chi phí–dịch vụ, không thắng trên mọi chỉ tiêu và không phải global optimum.

**Tốt nhất trong ML là LightGBM mask+scaling (EXP06S):** 4.065,0 EUR (−6,2067% so benchmark), fill 78,2712%; vẫn cao hơn Croston 52,6 EUR. Unscaled masked LightGBM và quantile hybrid **không vượt benchmark**. CatBoost raw+scale 4.290,0 EUR nhỉnh hơn CatBoost mask+scale 4.296,2 EUR về cost dù Phase 6 mask+scale có MAE tốt; service của cả hai thấp. Không có cơ sở nói masking luôn tốt hơn raw.

Official benchmark có pooled MAE thấp nhất trong tập này (1,6540), nhưng không có cost thấp nhất. Cost còn phụ thuộc hướng sai số, độ bao phủ, lead time, initial pipeline và tồn cuối, không chỉ độ lớn sai số điểm.

Bảng cost từng tuần (Week 1–2 là setup, chỉ Week 3–8 cộng vào score):

{table(week_table)}

![So sánh chi phí](../reports/final_experiments/{RUN}/cost_comparison.png)

Nhận xét: Croston và các bản scaling tiết kiệm holding, trong khi phần lớn bản ML không scaling có shortage cao hơn. Không chọn lại tham số bằng thứ hạng này.

![Giảm cost](../reports/final_experiments/{RUN}/cost_reduction.png)

Nhận xét: cột âm cho thấy cấu hình không vượt benchmark; giữ nguyên các kết quả bất lợi trong báo cáo.

![Holding và shortage](../reports/final_experiments/{RUN}/cost_breakdown.png)

Nhận xét: chi phí thấp có thể đi cùng lost sales cao; cần báo cả hai thành phần để tránh diễn giải tiết kiệm như tăng chất lượng phục vụ.

![Fill rate](../reports/final_experiments/{RUN}/fill_rate.png)

Nhận xét: benchmark phục vụ tốt hơn các chính sách tiết kiệm cost trong bảng; mục tiêu cost hiện tại không có ràng buộc service level tối thiểu.

## 5. Forecast theo horizon và diễn biến tồn kho

{table(selected)}

WAPE trong bảng là tỷ lệ (nhân 100 để ra %); Bias âm là dự báo thấp. Bảng đầy đủ mọi experiment/horizon ở `forecast_metrics_horizon.csv`, MASE hợp lệ/support counts được lưu riêng. Forecast số thực, order được làm tròn nguyên không âm theo policy đã khóa.

![Actual và Forecast](../reports/final_experiments/{RUN}/actual_forecast.png)

Nhận xét: tổng hợp theo tuần có thể che sai số ngược chiều giữa SKU; xem đồng thời metric trên từng observation và bảng SKU. Không dùng biểu đồ để retune.

![Diễn biến tồn kho](../reports/final_experiments/{RUN}/inventory_trajectory.png)

Nhận xét: tồn thấp giúp giảm holding nhưng tăng khả năng mất bán hàng; tail Week 7–8 không có đơn mới làm kết quả phụ thuộc finite horizon. Hàng đang vận chuyển cuối kỳ không có salvage/terminal charge bổ sung ngoài rule chính thức.

Quantile coverage q0,9 H1/H2/H3 lần lượt 84,8080%/86,8392%/88,2860%, thấp hơn mức 90%; pinball tương ứng 0,5729/0,5326/0,5015. q0,1 coverage khoảng 42–43% chịu ảnh hưởng demand rời rạc/zero và ties; coverage không bằng inventory fill rate. Crossing vectors trước rearrangement của nhánh cập nhật past flags được ghi trong nhật ký: {validation['quantile_crossings_before_repair']}; xử lý sắp thứ tự tăng dần đã khóa, không điều chỉnh bằng test. Bảng `quantile_metrics.csv` là nhánh quantile có cập nhật past flags; không bịa bảng calibration/crossing riêng cho EXP08N.

## 6. Ablation và phân tích thất bại

{table(ablation)}

Chênh lệch là variant − reference. Scaling raw LightGBM giảm 714,4 EUR, scaling mask giảm 788,6 EUR trong test này. Masking không scaling tăng 29 EUR; CatBoost masking khi đã scale tăng 6,2 EUR. EXP07 không thay đổi do k=0. Quantile hybrid so EXP06 giảm 103 EUR và tăng fill 7,7501 điểm phần trăm, nhưng vẫn thua benchmark 416,6 EUR. EXP08N chênh −1,2 EUR so EXP08; đây là quan sát cụ thể, không kết luận cờ stockout không quan trọng. So model family chỉ sạch khi preprocessing/scaling/policy giữ chung; so benchmark với ML gồm cả khác biệt forecast và rule.

Các khả năng có căn cứ: pilot ML chỉ 2 trials/family và tối đa 80 cây; nhu cầu gián đoạn/zero làm sai số lớn ở đỉnh, masking làm giảm số nhãn học được; scaling giảm khác biệt độ lớn giữa chuỗi. Đây là giải thích phù hợp với bằng chứng, không chứng minh nguyên nhân duy nhất. Imputation/masking không khôi phục chắc chắn nhu cầu thật bị mất. Không đổi tham số để ép ML thắng.

Phân phối hiệu quả đủ 599 cặp (so cost benchmark, tolerance 1e-9):

{table(effect.reset_index())}

Ví dụ các SKU làm tăng cost nhiều nhất của những nhóm trọng tâm (không loại khỏi metric):

{table(worst[['experiment','Store','Product','total_cost','benchmark_cost','cost_difference','lost_sales']])}

Median chênh cost của Croston bằng 0 dù tổng tốt hơn: lợi ích không đồng đều, có SKU xấu đi rõ rệt. CSV đầy đủ `sku_metrics.csv`, `sku_effect_distribution.csv`, `sku_effect_counts.csv`, `failure_cases.csv` giữ cả lợi và hại. Các trường hợp đỉnh demand và policy thiếu buffer cần được nghiên cứu ở dữ liệu phát triển tương lai, không sửa trên test này.

Ví dụ Store 61–Product 124 có 576 đơn vị demand trong Week 3–8: Croston mất 127 đơn vị, cost 151,6 EUR so benchmark 71,2 EUR; EXP06 mất 213 đơn vị và cost 228,0 EUR. Những chuỗi sản lượng lớn có thể làm mất nhiều doanh số dù tiết kiệm holding ở các chuỗi khác. Croston tốt hơn benchmark ở 290 SKU, hòa 76, xấu hơn 233; EXP06S tốt hơn ở 300 nhưng xấu hơn ở 254. Tổng cost tốt hơn không bảo đảm mọi SKU có lợi.

![Phân phối theo SKU](../reports/final_experiments/{RUN}/sku_cost_distribution.png)

Nhận xét: bên trái 0 là các SKU tiết kiệm chi phí; đuôi bên phải vẫn có thiệt hại lớn. Không coi các SKU dùng chung store/product và thời gian là mẫu độc lập cho kiểm định.

Tương quan mô tả qua 16 experiment: {json.dumps(correlation,ensure_ascii=False)}. Có nhiều forecast giống nhau, cost khác policy và các experiment dùng chung demand, nên không coi đây là 16 mẫu độc lập hoặc bằng chứng nhân quả. Không báo p-value/CI giả định các dòng độc lập.

![Sai số và cost](../reports/final_experiments/{RUN}/error_cost.png)

Nhận xét: tương quan dương trong tập này không bảo đảm giảm MAE luôn giảm cost; benchmark và Croston là ví dụ thứ hạng không đồng nhất.

## 7. Độ ổn định lịch sử

Năm block không chồng lấn, mỗi block 8 tuần trên 40 tuần historical validation; 6 quyết định/score 6 tuần cuối, common MA13 warm-up và cùng demand/state trong từng block. Dùng OOF đúng thời điểm, không lấy final model fit 157 tuần để dự báo quá khứ. Không chạy EXP08N vì không có OOF đúng kịch bản thiếu cờ. Không tune lại.

{table(stability)}

Mean cost reduction của Croston 3,3383% (std 16,4110 điểm %); LightGBM raw+scale 9,4061% (std 9,8828 điểm %), mask+scale 7,5648% (std 11,1628 điểm %). Các policy có block kém benchmark; không khẳng định ổn định thắng mọi giai đoạn. Các block có thể trùng dữ liệu từng dùng chọn params/policy, nên chỉ là stability diagnostic, không phải tập kiểm thử độc lập thứ hai. Không bootstrap vì chỉ có 8 tuần test và phụ thuộc thời gian/cấp chuỗi; không suy luận từ resampling từng dòng độc lập.

## 8. Sensitivity riêng, không tối ưu lại

Cost grid: holding 0,1/0,2/0,4 × shortage 0,5/1/2, 16 experiments; dùng đơn/path đã khóa và chỉ tái tính cost. Ví dụ holding=0,1, shortage=2: benchmark 3.784,0 EUR, Croston 5.115,7 EUR; ưu thế cost đảo chiều khi phạt mất bán hàng cao. Các heatmap là what-if, không phải official score mới hoặc policy được tối ưu theo cost mới.

![Sensitivity Croston](../results/sensitivity/{RUN}/heatmap_EXP03.png)

Nhận xét: tăng penalty shortage làm chính sách tồn thấp mất lợi thế; kết luận phụ thuộc đơn vị và tỷ lệ chi phí.

Lead time 1/2/3: thí nghiệm **riêng trên historical MA26**, protection L+1, 26 tuần MA13 warm-up từ zero, state/pipeline khởi tạo phù hợp từng L; đánh giá 8 tuần lịch sử cuối. Không tái dùng initial pipeline L2 cho L khác, không giả model H4 từ H1–H3.

{table(lead)}

Tăng L đi cùng tăng protection buffer theo rule này, nên đây là sensitivity của cả hệ thống rule tương thích, không cô lập tác động nhân quả của riêng lead time. Terminal pipeline báo riêng; không tính salvage, không gọi các cost này là Official Test hoặc kết quả ML.

## 9. Runtime và tệp bàn giao

Wallclock stage giây: `{json.dumps(runtime)}`. Tổng khoảng 261,07 giây cho run hoàn chỉnh, không gồm preflight, lần chạy dở hoặc huấn luyện Phase 6. `decision_runtime.csv` ghi thời gian theo quyết định; feature/forecast cache chia sẻ làm timing phụ thuộc thứ tự experiment, không dùng để tuyên bố latency độc lập của từng model.

![Runtime](../reports/final_experiments/{RUN}/runtime.png)

Nhận xét: sequential replay chiếm phần lớn runtime; thời gian ở đây đo thực thi trên máy hiện tại, không ngoại suy thành production SLA.

- [Manifest](../results/official_test/{RUN}/manifest.json), SHA và event journal trong cùng thư mục; preflight XML/text lưu kèm.
- [Comparison CSV](../results/official_test/{RUN}/comparison.csv), `cost_by_policy.csv`, `weekly_costs.csv`, horizon/overall/common-support CSVs; forecasts/actuals/quantiles/inventory paths dạng Parquet; 96 submissions đúng schema.
- [Ablation và stability](../results/ablation/{RUN}/official_ablation.csv); cost/lead sensitivity và 16 heatmaps ở `results/sensitivity/{RUN}/`.
- 9 biểu đồ tại `reports/final_experiments/{RUN}/`; bảng/failure cases và kiểm tra sau chạy giữ nguyên dữ liệu thực.
- Chạy lại mới sẽ tạo manifest/run mới bằng `scripts/run_experiments.py`; Official Test đã được quan sát, mọi lần tiếp theo phải công khai là replay, không làm mất lịch sử.

## 10. Giới hạn khoa học và điểm dừng

8 tuần test ngắn, chỉ 6 tuần score, một seed, finite candidate grid, ML budget nhỏ, quan sát sales có censoring, không biết true lost demand ngoài giả định simulator. Chưa có Monte Carlo, không xác lập global optimum, không có chứng minh significance hoặc thắng mọi SKU. Có prior test exposure/technical rerun đã công khai. Chi phí tốt nhất đi kèm service thấp hơn benchmark; không đề xuất triển khai thực tế chỉ từ score. Đã hoàn tất Phase 8 và dừng, không tạo dashboard hay chuyển Phase 9.
'''
(ROOT/'docs/EXPERIMENT_RESULTS.md').write_text(report,encoding='utf-8')
for file in ['comparison.csv','cost_by_policy.csv','weekly_costs.csv','forecast_metrics_horizon.csv','manifest.json','technical_correction_audit.json']:
    shutil.copy2(p/file,out/file)
print(json.dumps(validation,ensure_ascii=False,indent=2))
