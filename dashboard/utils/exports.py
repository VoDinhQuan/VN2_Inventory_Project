"""Validated VN2 export and provenance packages; never write source artifacts."""
from io import BytesIO
import json
import zipfile
import pandas as pd
from src.submission import normalize_order


def vn2_csv(orders: pd.DataFrame, pairs: pd.DataFrame) -> bytes:
    """Reject subsets/duplicates/missing/negative/fractional units; canonical full template."""
    template=pairs.sort_values('template_ordinal')[['store_id','product_id']].rename(columns={'store_id':'Store','product_id':'Product'})
    index=pd.MultiIndex.from_frame(template)
    frame=orders.rename(columns={'store_id':'Store','product_id':'Product','quantity':'Orders'}).set_index(['Store','Product'])
    normalized=normalize_order(frame[['Orders']],index,align_by_key=True)
    return normalized.rename('Orders').reset_index().to_csv(index=False).encode('utf-8')


def report_zip(frames: dict[str,pd.DataFrame], metadata: dict) -> bytes:
    buffer=BytesIO()
    with zipfile.ZipFile(buffer,'w',compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr('provenance.json',json.dumps(metadata,ensure_ascii=False,indent=2,default=str))
        for name,frame in frames.items():
            if '/' in name or '\\' in name or '..' in name:raise ValueError('Invalid export filename')
            archive.writestr(name+'.csv',frame.to_csv(index=False))
    return buffer.getvalue()
