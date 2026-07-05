import streamlit as st
import pandas as pd

# إعدادات الصفحة
st.set_page_config(page_title="مدير التجارة الذكي", page_icon="📈", layout="wide")

# تفعيل إدارة البيانات في الذاكرة (للتجربة)
if 'products' not in st.session_state:
    st.session_state.products = pd.DataFrame(columns=['المنتج', 'تكلفة الوحدة (رأس المال)', 'سعر البيع', 'الكمية المتوفرة'])

if 'sales' not in st.session_state:
    st.session_state.sales = pd.DataFrame(columns=['المنتج', 'الكمية المباعة', 'إجمالي الإيراد', 'صافي الربح'])

# عنوان التطبيق
st.title("📈 نظام إدارة المنتجات، رأس المال والأرباح")
st.write("تابع أعمالك التجارية بكل سهولة ومن مكان واحد.")
st.markdown("---")

# --- الحسابات المالية الإجمالية ---
total_capital = (st.session_state.products['تكلفة الوحدة (رأس المال)'] * st.session_state.products['الكمية المتوفرة']).sum()
total_revenue = st.session_state.sales['إجمالي الإيراد'].sum()
total_profit = st.session_state.sales['صافي الربح'].sum()

# عرض المؤشرات المالية الرئيسية
col1, col2, col3 = st.columns(3)
with col1:
    st.metric(label="💰 إجمالي رأس المال المستثمر (في المخزن)", value=f"${total_capital:,.2f}")
with col2:
    st.metric(label="🛍️ إجمالي الإيرادات (المبيعات)", value=f"${total_revenue:,.2f}")
with col3:
    st.metric(label="💵 صافي الأرباح المحققة", value=f"${total_profit:,.2f}", delta=f"{total_profit:,.2f}")

st.markdown("---")

# --- تقسيم الواجهة إلى أقسام ---
tab1, tab2, tab3 = st.tabs(["📦 إدارة المخزن والمنتجات", "🛒 تسجيل حركة بيع", "📊 تقارير الأداء"])

# القسم الأول: إضافة وتعديل المنتجات
with tab1:
    st.header("اضافة منتج جديد للمخزن")
    with st.form("product_form", clear_on_submit=True):
        p_name = st.text_input("اسم المنتج")
        p_cost = st.number_input("تكلفة الوحدة (سعر التكلفة عليّ)", min_value=0.0, step=0.5)
        p_price = st.number_input("سعر بيع الوحدة للزبون", min_value=0.0, step=0.5)
        p_qty = st.number_input("الكمية المتاحة في المخزن", min_value=1, step=1)
        
        submit_p = st.form_submit_button("إضافة المنتج للمخزن")
        
        if submit_p and p_name:
            new_p = pd.DataFrame([[p_name, p_cost, p_price, p_qty]], columns=st.session_state.products.columns)
            st.session_state.products = pd.concat([st.session_state.products, new_p], ignore_index=True)
            st.success(f"تمت إضافة {p_name} بنجاح!")
            st.rerun()

    st.subheader("📦 المنتجات الحالية بالمخزن")
    if not st.session_state.products.empty:
        st.dataframe(st.session_state.products, use_container_width=True)
    else:
        st.info("المخزن فارغ حالياً. أضف منتجاتك في الأعلى.")

# القسم الثاني: تسجيل المبيعات وحساب الأرباح تلقائياً
with tab2:
    st.header("تسجيل عملية بيع جديدة")
    if not st.session_state.products.empty:
        with st.form("sale_form", clear_on_submit=True):
            selected_product = st.selectbox("اختر المنتج المباع", st.session_state.products['المنتج'].unique())
            sale_qty = st.number_input("الكمية المباعة", min_value=1, step=1)
            
            submit_s = st.form_submit_button("تسجيل البيعة وتحديث الأرباح")
            
            if submit_s:
                # جلب تفاصيل المنتج المالية
                prod_details = st.session_state.products[st.session_state.products['المنتج'] == selected_product].iloc[0]
                
                if sale_qty <= prod_details['الكمية المتوفرة']:
                    cost_price = prod_details['تكلفة الوحدة (رأس المال)']
                    selling_price = prod_details['سعر البيع']
                    
                    revenue = sale_qty * selling_price
                    profit = (selling_price - cost_price) * sale_qty
                    
                    # تسجيل البيعة
                    new_sale = pd.DataFrame([[selected_product, sale_qty, revenue, profit]], columns=st.session_state.sales.columns)
                    st.session_state.sales = pd.concat([st.session_state.sales, new_sale], ignore_index=True)
                    
                    # تحديث الكمية في المخزن
                    st.session_state.products.loc[st.session_state.products['المنتج'] == selected_product, 'الكمية المتوفرة'] -= sale_qty
                    
                    st.success(f"تم تسجيل البيعة! الإيراد: ${revenue} | الربح الصافي: ${profit}")
                    st.rerun()
                else:
                    st.error("الكمية المطلوبة أكبر من المتوفرة في المخزن!")
    else:
        st.warning("يجب إضافة منتجات في المخزن أولاً لتتمكن من البيع.")

# القسم الثالث: عرض الفواتير وحركة المبيعات
with tab3:
    st.header("📊 سجل المبيعات وتفاصيل الأرباح")
    if not st.session_state.sales.empty:
        st.dataframe(st.session_state.sales, use_container_width=True)
        
        # رسم بياني بسيط لأكثر المنتجات ربحاً
        st.subheader("📈 المنتجات الأكثر تحقيقاً للأرباح")
        profit_chart = st.session_state.sales.groupby('المنتج')['صافي الربح'].sum()
        st.bar_chart(profit_chart)
    else:
        st.info("لم يتم تسجيل أي مبيعات بعد.")