"""Human-readable reasons from as-of policy arithmetic, not retrospective demand."""
import pandas as pd
from .policies import PolicySpec


def explain_orders(decisions: pd.DataFrame,spec: PolicySpec,origin) -> pd.DataFrame:
    """Retain numeric trace and a Vietnamese decision reason for every SKU."""
    output=decisions.copy()
    output['forecast_origin']=pd.Timestamp(origin)
    output['receipt_week']=pd.Timestamp(origin)+pd.Timedelta(weeks=3)
    output['policy']=spec.family; output['coverage']=spec.coverage
    output['safety_factor']=spec.safety_factor; output['quantile']=spec.quantile
    output['reason_vi']=['Không đặt: tồn kho cơ sở đã đủ mục tiêu.' if q==0
                         else 'Đặt ceil(max(mục tiêu − tồn kho cơ sở, 0)); không chuyển lost sales thành backorder.' for q in output.Orders]
    return output
