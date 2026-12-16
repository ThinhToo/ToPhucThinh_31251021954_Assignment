import streamlit as st
import pandas as pd
from pathlib import Path

st.set_page_config(page_title="Dashboard siêu thị", layout="wide")
st.title("Dashboard doanh thu và lợi nhuận siêu thị")

DATA_FILE = Path(__file__).resolve().parent / "data" / "supermarket_sales.csv"
@st.cache_data
def load_data(path):
    data = pd.read_csv(path, parse_dates=["ngay"])
    data["doanh_thu_truoc_vat"] = data["tong_tien"] / 1.08
    data["bien_loi_nhuan_pct"] = data["loi_nhuan_gop"] / data["doanh_thu_truoc_vat"] * 100
    data["thang"] = data["ngay"].dt.month
    return data

try:
    df = load_data(DATA_FILE)
except FileNotFoundError:
    st.error(f"Không tìm thấy dữ liệu: {DATA_FILE}. Hãy đặt app.py cùng cấp với thư mục data/.")
    st.stop()

st.sidebar.header("Bộ lọc")
thanh_pho_options = ["Tất cả"] + sorted(df["thanh_pho"].dropna().unique().tolist())
nhom_options = ["Tất cả"] + sorted(df["nhom_hang"].dropna().unique().tolist())
chon_tp = st.sidebar.selectbox("Thành phố", thanh_pho_options)
chon_nhom = st.sidebar.selectbox("Nhóm hàng", nhom_options)

loc = df.copy()
if chon_tp != "Tất cả":
    loc = loc[loc["thanh_pho"] == chon_tp]
if chon_nhom != "Tất cả":
    loc = loc[loc["nhom_hang"] == chon_nhom]

if loc.empty:
    st.warning("Không có giao dịch phù hợp với bộ lọc.")
    st.stop()

col1, col2, col3, col4 = st.columns(4)
col1.metric("Số hóa đơn", f"{loc['ma_hoa_don'].nunique():,}")
col2.metric("Doanh thu", f"{loc['tong_tien'].sum():,.0f} nghìn đ")
col3.metric("Lợi nhuận gộp", f"{loc['loi_nhuan_gop'].sum():,.0f} nghìn đ")
col4.metric("Biên lợi nhuận", f"{loc['bien_loi_nhuan_pct'].mean():.1f}%")

loc_thang = loc.groupby(loc["ngay"].dt.to_period("M").astype(str))["tong_tien"].sum().rename("doanh_thu").reset_index()
loc_thang.columns = ["thang", "doanh_thu"]
st.subheader("Doanh thu theo tháng")
st.line_chart(loc_thang.set_index("thang")["doanh_thu"])

st.subheader("Doanh thu theo nhóm hàng")
by_group = loc.groupby("nhom_hang")["tong_tien"].sum().sort_values(ascending=False)
st.bar_chart(by_group)

st.subheader("Dữ liệu giao dịch")
st.dataframe(loc.head(100), use_container_width=True)
