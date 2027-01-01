import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from openai import OpenAI

st.set_page_config(page_title="Mini BI Multi-Agent + LLM", page_icon="📊", layout="wide")

st.title("📊 Mini Business Intelligence — Multi-Agent + LLM")
st.caption("Demo sederhana: Python menghitung angka, LLM membantu menafsirkan hasil dan menyusun rekomendasi.")

# ---------------------------
# Data contoh sintetis
# ---------------------------
@st.cache_data
def make_data():
    rng = np.random.default_rng(42)
    n = 1800
    dates = pd.date_range("2025-01-01", "2025-12-31", periods=n)
    products = ["Laptop", "Smartphone", "Tablet", "Headphone", "Smartwatch", "Monitor"]
    categories = {
        "Laptop": "Elektronik", "Smartphone": "Elektronik", "Tablet": "Elektronik",
        "Headphone": "Aksesori", "Smartwatch": "Aksesori", "Monitor": "Elektronik"
    }
    regions = ["Yogyakarta", "Jakarta", "Bandung", "Surabaya", "Semarang"]
    price_ranges = {
        "Laptop": (7000000, 15000000), "Smartphone": (2500000, 9000000),
        "Tablet": (2000000, 6500000), "Headphone": (250000, 1800000),
        "Smartwatch": (500000, 3500000), "Monitor": (1500000, 5000000)
    }
    product = rng.choice(products, n)
    units = rng.integers(1, 6, n)
    price = np.array([rng.integers(*price_ranges[p]) for p in product])
    cost = (price * rng.uniform(0.62, 0.82, n)).astype(int)
    df = pd.DataFrame({
        "Tanggal": dates,
        "Produk": product,
        "Kategori": [categories[p] for p in product],
        "Wilayah": rng.choice(regions, n),
        "Unit": units,
        "Harga": price,
        "Biaya": cost
    })
    df["Pendapatan"] = df["Unit"] * df["Harga"]
    df["Laba"] = df["Unit"] * (df["Harga"] - df["Biaya"])
    df["Bulan"] = df["Tanggal"].dt.to_period("M").astype(str)
    return df.sort_values("Tanggal")

df = make_data()

# ---------------------------
# Sidebar filter
# ---------------------------
st.sidebar.header("Filter Data")
regions = st.sidebar.multiselect("Wilayah", sorted(df["Wilayah"].unique()), default=sorted(df["Wilayah"].unique()))
categories = st.sidebar.multiselect("Kategori", sorted(df["Kategori"].unique()), default=sorted(df["Kategori"].unique()))
products = st.sidebar.multiselect("Produk", sorted(df["Produk"].unique()), default=sorted(df["Produk"].unique()))

filtered = df[
    df["Wilayah"].isin(regions) &
    df["Kategori"].isin(categories) &
    df["Produk"].isin(products)
].copy()

if filtered.empty:
    st.warning("Tidak ada data untuk kombinasi filter tersebut. Silakan ubah filter.")
    st.stop()

# ---------------------------
# Research Agent
# ---------------------------
research = {
    "jumlah_transaksi": int(len(filtered)),
    "tanggal_awal": filtered["Tanggal"].min().strftime("%d-%m-%Y"),
    "tanggal_akhir": filtered["Tanggal"].max().strftime("%d-%m-%Y"),
    "jumlah_wilayah": int(filtered["Wilayah"].nunique()),
    "jumlah_produk": int(filtered["Produk"].nunique()),
    "jumlah_kategori": int(filtered["Kategori"].nunique()),
    "missing_values": int(filtered.isna().sum().sum())
}

# ---------------------------
# Data Analysis Agent (deterministic Python)
# ---------------------------
total_revenue = float(filtered["Pendapatan"].sum())
total_profit = float(filtered["Laba"].sum())
total_units = int(filtered["Unit"].sum())
margin = (total_profit / total_revenue * 100) if total_revenue else 0.0

monthly = filtered.groupby("Bulan", as_index=False).agg(
    Pendapatan=("Pendapatan", "sum"),
    Laba=("Laba", "sum")
)
by_product = filtered.groupby("Produk", as_index=False).agg(
    Pendapatan=("Pendapatan", "sum"),
    Laba=("Laba", "sum"),
    Unit=("Unit", "sum")
).sort_values("Laba", ascending=False)
by_region = filtered.groupby("Wilayah", as_index=False).agg(
    Pendapatan=("Pendapatan", "sum"),
    Laba=("Laba", "sum")
).sort_values("Pendapatan", ascending=False)
by_category = filtered.groupby("Kategori", as_index=False).agg(
    Pendapatan=("Pendapatan", "sum"),
    Laba=("Laba", "sum")
).sort_values("Laba", ascending=False)

# ---------------------------
# Dashboard
# ---------------------------
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Pendapatan", f"Rp {total_revenue:,.0f}".replace(",", "."))
c2.metric("Total Laba", f"Rp {total_profit:,.0f}".replace(",", "."))
c3.metric("Unit Terjual", f"{total_units:,}".replace(",", "."))
c4.metric("Margin Laba", f"{margin:.1f}%")

left, right = st.columns(2)
with left:
    st.subheader("Tren Pendapatan Bulanan")
    st.plotly_chart(px.line(monthly, x="Bulan", y="Pendapatan", markers=True), use_container_width=True)
with right:
    st.subheader("Laba per Produk")
    st.plotly_chart(px.bar(by_product, x="Produk", y="Laba"), use_container_width=True)

left, right = st.columns(2)
with left:
    st.subheader("Pendapatan per Wilayah")
    st.plotly_chart(px.bar(by_region, x="Wilayah", y="Pendapatan"), use_container_width=True)
with right:
    st.subheader("Ringkasan per Kategori")
    st.dataframe(by_category, use_container_width=True, hide_index=True)

with st.expander("Lihat data transaksi"):
    st.dataframe(filtered, use_container_width=True, hide_index=True)

# ---------------------------
# Multi-agent orchestration
# ---------------------------
st.divider()
st.header("🤖 Analisis Multi-Agent dengan LLM")

st.markdown("""
Alur kerja demo:
1. **Research Agent** memeriksa cakupan dan kualitas data.
2. **Data Analysis Agent** menghitung KPI dan ringkasan secara deterministik dengan Python.
3. **Decision Support Agent** menggunakan LLM untuk menafsirkan temuan dan menyusun opsi keputusan.
4. **Reporting Agent** menyajikan ringkasan eksekutif dalam bahasa Indonesia.
""")

question = st.text_area(
    "Pertanyaan bisnis",
    value="Apa temuan utama dari kinerja penjualan ini dan tindakan apa yang sebaiknya diprioritaskan manajemen?",
    height=90
)

def rupiah(x):
    return "Rp " + f"{x:,.0f}".replace(",", ".")

if st.button("Jalankan analisis dengan LLM", type="primary"):
    if not question.strip():
        st.warning("Tuliskan pertanyaan bisnis terlebih dahulu.")
    else:
        try:
            api_key = st.secrets.get("GROQ_API_KEY", "")
            if not api_key:
                st.error("GROQ_API_KEY belum ditemukan. Tambahkan melalui Streamlit App → Settings → Secrets.")
            else:
                client = OpenAI(
                    api_key=api_key,
                    base_url="https://api.groq.com/openai/v1"
                )

                # Ringkasan numerik yang dihitung Python; bukan seluruh data mentah.
                context = {
                    "cakupan_data": research,
                    "kpi": {
                        "total_pendapatan": rupiah(total_revenue),
                        "total_laba": rupiah(total_profit),
                        "unit_terjual": total_units,
                        "margin_laba_persen": round(margin, 2)
                    },
                    "pendapatan_dan_laba_per_produk": by_product.to_dict(orient="records"),
                    "pendapatan_dan_laba_per_wilayah": by_region.to_dict(orient="records"),
                    "pendapatan_dan_laba_per_kategori": by_category.to_dict(orient="records"),
                    "tren_bulanan": monthly.to_dict(orient="records")
                }

                system_prompt = """
Anda adalah analis Business Intelligence yang membantu manajemen.
Jawab dalam bahasa Indonesia yang formal, jelas, dan tidak bertele-tele.
Gunakan hanya angka dan informasi pada konteks yang diberikan.
Jangan mengarang angka atau menyatakan sebab-akibat yang tidak dibuktikan data.
Bedakan fakta data, interpretasi, dan rekomendasi.
Jika data tidak cukup untuk menyimpulkan sesuatu, nyatakan keterbatasannya.
Susun jawaban dengan bagian:
1. Temuan utama
2. Interpretasi bisnis
3. Tiga rekomendasi prioritas (sertakan alasan dan indikator pemantauan)
4. Keterbatasan analisis
"""

                with st.spinner("Agent sedang menganalisis ringkasan data..."):
                    response = client.chat.completions.create(
                        model="openai/gpt-oss-20b",
                        messages=[
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": "Pertanyaan bisnis: " + question + "\n\nRingkasan data terhitung:\n" + str(context)}
                        ],
                        temperature=0.2,
                        max_tokens=1400
                    )
                    answer = response.choices[0].message.content
                    st.session_state["llm_answer"] = answer
                    st.session_state["last_question"] = question

        except Exception as e:
            st.error("Analisis LLM gagal dijalankan. Periksa API key, kuota Groq, nama model, dan koneksi aplikasi.")
            st.caption(f"Pesan teknis: {e}")

if st.session_state.get("llm_answer"):
    st.subheader("Hasil Decision Support & Reporting Agent")
    st.markdown(st.session_state["llm_answer"])

with st.expander("Aktivitas masing-masing agent"):
    st.markdown("**1. Research Agent — Python**")
    st.json(research)
    st.markdown("**2. Data Analysis Agent — Python**")
    st.write("Menghitung KPI, tren bulanan, dan agregasi produk, wilayah, serta kategori.")
    st.markdown("**3. Decision Support Agent — LLM**")
    st.write("Menafsirkan hasil perhitungan dan menyusun rekomendasi berbasis konteks.")
    st.markdown("**4. Reporting Agent — LLM**")
    st.write("Menyusun temuan dan rekomendasi menjadi laporan eksekutif.")

st.caption("Catatan: data pada demo ini sintetis. Hasil analisis bukan dasar keputusan bisnis nyata.")
