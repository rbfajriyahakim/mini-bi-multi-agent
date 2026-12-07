import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.set_page_config(page_title="Mini BI Multi-Agent", page_icon="📊", layout="wide")

st.title("📊 Mini Business Intelligence Multi-Agent System")
st.caption("Demonstrasi sederhana empat agent: Research, Data Analysis, Decision Support, dan Reporting.")

@st.cache_data
def make_data():
    rng = np.random.default_rng(42)
    n = 1800
    dates = pd.date_range("2025-01-01", "2025-12-31", periods=n)
    products = {
        "Laptop": ("Elektronik", 8500000, 6900000),
        "Smartphone": ("Elektronik", 4200000, 3200000),
        "Headphone": ("Aksesori", 650000, 350000),
        "Keyboard": ("Aksesori", 450000, 240000),
        "Office Chair": ("Furnitur", 1800000, 1250000),
        "Desk": ("Furnitur", 2300000, 1650000),
    }
    names = list(products)
    chosen = rng.choice(names, n)
    regions = rng.choice(["Barat", "Tengah", "Timur"], n, p=[0.4, 0.35, 0.25])
    units = rng.integers(1, 6, n)
    rows = []
    for i, p in enumerate(chosen):
        cat, price, cost = products[p]
        # Small seasonal variation for a more interesting monthly chart
        seasonal = 1 + 0.12 * np.sin((dates[i].month - 1) / 12 * 2 * np.pi)
        actual_price = int(price * seasonal)
        rows.append((dates[i], p, cat, regions[i], int(units[i]), actual_price, cost))
    df = pd.DataFrame(rows, columns=["Tanggal", "Produk", "Kategori", "Wilayah", "Unit", "Harga", "Biaya"])
    df["Pendapatan"] = df["Unit"] * df["Harga"]
    df["Laba"] = df["Unit"] * (df["Harga"] - df["Biaya"])
    return df

df = make_data()

# Sidebar filters
st.sidebar.header("Filter Dashboard")
regions = st.sidebar.multiselect("Wilayah", sorted(df["Wilayah"].unique()), default=sorted(df["Wilayah"].unique()))
categories = st.sidebar.multiselect("Kategori", sorted(df["Kategori"].unique()), default=sorted(df["Kategori"].unique()))
filtered = df[df["Wilayah"].isin(regions) & df["Kategori"].isin(categories)].copy()

if filtered.empty:
    st.warning("Tidak ada data untuk kombinasi filter ini. Silakan pilih wilayah atau kategori lain.")
    st.stop()

# Four simple agents
class ResearchAgent:
    def run(self, data):
        return {
            "rows": len(data),
            "period": f"{data['Tanggal'].min():%d %b %Y} – {data['Tanggal'].max():%d %b %Y}",
            "regions": sorted(data["Wilayah"].unique().tolist()),
            "categories": sorted(data["Kategori"].unique().tolist()),
            "missing": int(data.isna().sum().sum()),
        }

class DataAnalysisAgent:
    def run(self, data):
        monthly = data.groupby(data["Tanggal"].dt.to_period("M"))[["Pendapatan", "Laba"]].sum().reset_index()
        monthly["Bulan"] = monthly["Tanggal"].astype(str)
        product = data.groupby("Produk")[["Pendapatan", "Laba"]].sum().reset_index().sort_values("Laba", ascending=False)
        region = data.groupby("Wilayah")[["Pendapatan", "Laba"]].sum().reset_index()
        revenue = data["Pendapatan"].sum()
        profit = data["Laba"].sum()
        return {"monthly": monthly, "product": product, "region": region,
                "revenue": revenue, "profit": profit,
                "margin": (profit / revenue * 100) if revenue else 0,
                "units": int(data["Unit"].sum())}

class DecisionSupportAgent:
    def run(self, analysis):
        product = analysis["product"]
        best = product.iloc[0]["Produk"] if len(product) else "-"
        weak = product.iloc[-1]["Produk"] if len(product) else "-"
        suggestions = [
            f"Prioritaskan evaluasi ketersediaan dan promosi produk dengan laba tertinggi: {best}.",
            f"Tinjau kembali harga, biaya, dan strategi pemasaran produk dengan laba terendah: {weak}.",
        ]
        if analysis["margin"] < 20:
            suggestions.append("Margin laba di bawah 20%; evaluasi struktur biaya dan diskon.")
        else:
            suggestions.append("Margin laba berada di atas 20%; pertahankan disiplin biaya dan pantau tren penjualan.")
        return suggestions

class ReportingAgent:
    def run(self, research, analysis, decisions):
        return (
            f"Analisis mencakup {research['rows']:,} transaksi pada periode {research['period']}. "
            f"Total pendapatan sebesar Rp{analysis['revenue']:,.0f} dan laba Rp{analysis['profit']:,.0f}, "
            f"dengan margin laba {analysis['margin']:.1f}%. "
            "Rekomendasi utama: " + " ".join(decisions)
        )

with st.spinner("Orchestrator sedang menjalankan empat agent..."):
    research = ResearchAgent().run(filtered)
    analysis = DataAnalysisAgent().run(filtered)
    decisions = DecisionSupportAgent().run(analysis)
    report = ReportingAgent().run(research, analysis, decisions)

st.subheader("Ringkasan Kinerja")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Pendapatan", f"Rp{analysis['revenue']/1e9:.2f} M")
c2.metric("Laba", f"Rp{analysis['profit']/1e9:.2f} M")
c3.metric("Margin Laba", f"{analysis['margin']:.1f}%")
c4.metric("Unit Terjual", f"{analysis['units']:,}")

left, right = st.columns(2)
with left:
    st.subheader("Tren Pendapatan Bulanan")
    fig = px.line(analysis["monthly"], x="Bulan", y="Pendapatan", markers=True,
                  labels={"Pendapatan": "Pendapatan (Rp)", "Bulan": "Bulan"})
    st.plotly_chart(fig, use_container_width=True)
with right:
    st.subheader("Laba per Produk")
    fig = px.bar(analysis["product"], x="Produk", y="Laba",
                 labels={"Laba": "Laba (Rp)", "Produk": "Produk"})
    st.plotly_chart(fig, use_container_width=True)

st.subheader("Pendapatan per Wilayah")
fig = px.bar(analysis["region"], x="Wilayah", y="Pendapatan", color="Wilayah",
             labels={"Pendapatan": "Pendapatan (Rp)"})
st.plotly_chart(fig, use_container_width=True)

st.divider()
st.subheader("Aktivitas Multi-Agent")
with st.expander("1. Research Agent", expanded=True):
    st.write(f"Memeriksa **{research['rows']:,}** transaksi, periode **{research['period']}**, "
             f"{len(research['regions'])} wilayah, {len(research['categories'])} kategori.")
    st.write(f"Jumlah nilai kosong: **{research['missing']}**.")
with st.expander("2. Data Analysis Agent"):
    st.write("Menghitung pendapatan, laba, margin, tren bulanan, serta ringkasan produk dan wilayah.")
    st.dataframe(analysis["product"], use_container_width=True, hide_index=True)
with st.expander("3. Decision Support Agent"):
    for item in decisions:
        st.write("• " + item)
with st.expander("4. Reporting Agent", expanded=True):
    st.write(report)

st.caption("Catatan pembelajaran: versi ini menggunakan agent berbasis aturan Python, belum menggunakan LLM. Fokus demonstrasi adalah pembagian tugas, penggunaan tools/data, dan orkestrasi.")
