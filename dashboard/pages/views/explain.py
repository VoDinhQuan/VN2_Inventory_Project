import json
import streamlit as st
from dashboard.services import data
from dashboard.components.common import context,bar,table

stamp,scope=context()
model=data.model_info(stamp,scope['run_id'])
st.caption(f"Giải thích toàn mô hình {model['name']}. Bộ lọc SKU/ngày không biến global importance thành local SHAP của SKU đang chọn.")
importance=data.csv('results/forecasting/feature_importance.csv')
importance=importance.loc[importance.model.eq(model['name'])]
if importance.empty:
    explanations={'official':'Benchmark: bỏ qua tuần có flag False, hiệu chỉnh mùa vụ, MA13 deseasonalized và order-up-to 4 tuần; round theo code gốc.',
        'ma_26':'Moving Average 26: trung bình doanh số 26 tuần đã biết, lặp forecast cho H1–H3.',
        'croston':'Croston: làm trơn riêng kích thước lần bán dương và khoảng cách giữa các lần bán; dự báo bằng tỷ số hai trạng thái.',
        'sba':'SBA: hiệu chỉnh bias của Croston bằng hệ số (1 − alpha/2), alpha theo protocol đã khóa.'}
    st.markdown(explanations.get(model['name'],'Mô hình không có feature importance dạng cây được lưu.'))
else:
    provenance=data.explanation_provenance(model['name'])
    st.info(f"Importance/SHAP từ rolling OOF block fit đến {provenance['fit_cutoff']}, mẫu origin {provenance['sample_origin']}. Đây không phải final weights; metadata final bên dưới được trình bày riêng.")
    choice=st.selectbox('Thước đo giải thích',['mean_abs_shap','importance'],format_func=lambda x:'Mean |SHAP| — mẫu đánh giá đã lưu' if x=='mean_abs_shap' else 'Feature importance của mô hình',key='explain_metric')
    ranked=importance.sort_values(choice,ascending=False).head(20)
    bar(ranked,choice,'feature','20 đặc trưng quan trọng — global model, horizon đã lưu','explain_importance',orientation='h')
    table(importance[['feature','horizon','importance','mean_abs_shap']],'Global feature importance và SHAP đã lưu')
    st.caption('SHAP lấy từ mẫu historical đã lưu ở Phase 6; biểu đồ không được tính lại theo Official Test. Trị số SHAP thuộc không gian output của model trước inverse scaling khi dùng scaling. Không suy diễn nhân quả hoặc phục hồi chính xác cầu bị mất.')
st.subheader('Cấu hình và nguồn mô hình')
st.json({'model_id':model['model_id'],'version_scope':model['version_scope'],'training_cutoff':model['training_cutoff'],'config':model['config']})
st.markdown('**Diễn giải nghiệp vụ:** nhu cầu thật không quan sát trực tiếp; doanh số ghi nhận có thể bị stockout giới hạn. Masking chỉ loại nhãn nghi ngờ khỏi quá trình học; các proxy/imputation vẫn là ước lượng, không phải ground truth.')
