# Mini BI Multi-Agent (Streamlit)

Dashboard demonstrasi empat agent:
1. Research Agent
2. Data Analysis Agent
3. Decision Support Agent
4. Reporting Agent

## Menjalankan secara lokal
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy gratis dengan Streamlit Community Cloud
1. Unggah `app.py`, `requirements.txt`, dan `README.md` ke repository GitHub.
2. Buka https://share.streamlit.io dan masuk dengan GitHub.
3. Pilih **Create app**.
4. Pilih repository, branch `main`, dan file utama `app.py`.
5. Klik **Deploy**.

Versi ini menggunakan data sintetis dan agent berbasis aturan Python (belum menggunakan LLM).
