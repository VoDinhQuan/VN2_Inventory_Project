"""Paired baseline comparison, calibration, residuals and Vietnamese diagnostic figures."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from src.config import ROOT
from src.metrics import grouped_metrics


def main() -> None:
    """Evaluate identical OOF keys; no Official Test read."""
    output=ROOT/'results/forecasting'; d=pd.read_parquet(output/'oof_predictions.parquet')
    base=pd.read_parquet(ROOT/'results/baselines/oof_predictions.parquet')
    keys=['Store','Product','forecast_origin','target_week','horizon']
    meta=base.loc[base.model.eq('sba'),keys+['mase_scale','demand_pattern']]
    d=d.merge(meta,on=keys,validate='many_to_one')
    point=d.loc[d['quantile'].isna()].copy(); allpoint=pd.concat([point,base],ignore_index=True)
    grouped_metrics(allpoint,['model','horizon']).to_csv(output/'metrics_horizon.csv',index=False)
    grouped_metrics(allpoint,['model']).to_csv(output/'metrics_overall.csv',index=False)
    grouped_metrics(point,['model','horizon','demand_pattern']).to_csv(output/'metrics_pattern.csv',index=False)
    calibration=[]
    for (model,h,q),g in d.loc[d['quantile'].notna()].groupby(['model','horizon','quantile']):
        for column in ['prediction_raw','prediction']:
            error=g.actual-g[column]
            calibration.append({'model':model,'horizon':h,'quantile':q,'variant':column,'n':len(g),
                                'pinball_loss':float(np.maximum(q*error,(q-1)*error).mean()),'coverage':float(g.actual.le(g[column]).mean())})
    calibration=pd.DataFrame(calibration)
    calibration.to_csv(output/'quantile_calibration.csv',index=False)
    point['residual']=point.prediction-point.actual; point['absolute_error']=point.residual.abs()
    point.sort_values('absolute_error',ascending=False).head(100).to_csv(output/'worst_cases.csv',index=False)
    point.groupby(['model','horizon']).residual.agg(['mean','std','median','min','max']).to_csv(output/'residual_summary.csv')
    figures=output/'figures'; figures.mkdir(exist_ok=True)
    fig,ax=plt.subplots(figsize=(9,5))
    for h,g in calibration.loc[calibration.variant.eq('prediction')].groupby('horizon'):
        ax.plot(g['quantile'],g.coverage,marker='o',label=f'H{h}, sau rearrangement')
    ax.plot([0,1],[0,1],'--',label='Tham chiếu coverage=q (liên tục)')
    ax.set(title='Quantile calibration trên observed sales, có ties',xlabel='Phân vị q',ylabel='Tỷ lệ y ≤ dự báo'); ax.legend(); fig.tight_layout(); fig.savefig(figures/'quantile_calibration.png'); plt.close(fig)
    for name in point.model.unique():
        g=point.loc[point.model.eq(name)&point.horizon.eq(1)]
        fig,axes=plt.subplots(1,2,figsize=(13,5)); week=g.groupby('target_week')[['actual','prediction']].sum()
        axes[0].plot(week.index,week.actual,label='Doanh số quan sát'); axes[0].plot(week.index,week.prediction,label='Dự báo')
        axes[0].set(title=f'{name} — H1',xlabel='Tuần target',ylabel='Tổng đơn vị/tuần'); axes[0].legend()
        axes[1].hist(g.residual,bins=60,label='Dự báo − quan sát'); axes[1].set(xlabel='Sai số (đơn vị/SKU-tuần)',ylabel='Số quan sát',title='Phân phối residual'); axes[1].legend()
        fig.autofmt_xdate(); fig.tight_layout(); fig.savefig(figures/f'{name}.png'); plt.close(fig)
    imp=pd.read_csv(output/'feature_importance.csv')
    for name,g in imp.groupby('model'):
        fig,ax=plt.subplots(figsize=(9,6)); top=g.nlargest(12,'mean_abs_shap').sort_values('mean_abs_shap')
        ax.barh(top.feature,top.mean_abs_shap,label='Mean |SHAP| native, 256 dòng H1'); ax.set(title=name,xlabel='Đóng góp trong scale model, không causal',ylabel='Feature'); ax.legend(); fig.tight_layout(); fig.savefig(figures/f'shap_{name}.png'); plt.close(fig)
        fig,ax=plt.subplots(figsize=(9,6)); top=g.nlargest(12,'importance').sort_values('importance')
        ax.barh(top.feature,top.importance,label='Importance native: gain LGBM / CatBoost score'); ax.set(title=name,xlabel='Điểm importance (không so scale giữa family)',ylabel='Feature'); ax.legend(); fig.tight_layout(); fig.savefig(figures/f'importance_{name}.png'); plt.close(fig)
    curves=json.loads((output/'learning_curves.json').read_text())
    for family in ['lightgbm','catboost']:
        record=next(r for r in curves if r['model']==f'{family}_raw_scale0' and r['horizon']==1)
        fig,ax=plt.subplots(figsize=(9,5))
        for split,metrics in record['history'].items():
            for metric,values in metrics.items(): ax.plot(range(1,len(values)+1),values,label=f'{split}: {metric}')
        ax.set(title=f'Early stopping bên trong train — {family}, H1',xlabel='Vòng boosting',ylabel='Loss trong đơn vị model'); ax.legend(); fig.tight_layout(); fig.savefig(figures/f'learning_{family}.png'); plt.close(fig)
    print(grouped_metrics(allpoint,['model']).sort_values('MAE')[['model','MAE','RMSE','WAPE','Bias']].to_string(index=False))


if __name__=='__main__': main()
