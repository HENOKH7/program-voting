from datetime import datetime
from pathlib import Path
import sqlite3

import pandas as pd
import plotly.express as px
import streamlit as st
from streamlit_autorefresh import st_autorefresh

# Konfigurasi halaman untuk tampilan monitor/proyektor panitia.
st.set_page_config(
    page_title="Live Count OSIS",
    page_icon="🗳️",
    layout="wide",
)

st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@400;600;700&family=Manrope:wght@400;500;700&display=swap');

        :root {
            --ink: #102442;
            --ink-soft: #4e6486;
            --brand: #0f766e;
            --brand-2: #0f5f98;
            --bg: #f4f9ff;
            --panel: #ffffff;
            --line: #d9e7f8;
        }

        .stApp {
            font-family: 'Manrope', sans-serif;
            background:
                radial-gradient(circle at 0% 0%, #dff3ff 0%, transparent 35%),
                radial-gradient(circle at 100% 0%, #ddffea 0%, transparent 30%),
                var(--bg);
        }

        .dashboard-title {
            font-family: 'Outfit', sans-serif;
            font-size: 2.4rem;
            color: var(--ink);
            margin-bottom: 0.2rem;
        }

        .dashboard-subtitle {
            color: var(--ink-soft);
            margin-bottom: 1.2rem;
        }

        .stMetric {
            border: 1px solid var(--line);
            border-radius: 14px;
            background: var(--panel);
            padding: 10px;
        }

        .footer-note {
            color: #5f7494;
            font-size: 0.9rem;
            margin-top: 1rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "db.sqlite3"


def fetch_dashboard_data() -> tuple[pd.DataFrame, dict]:
    """Mengambil data kandidat dan statistik partisipasi dari database Django."""
    if not DB_PATH.exists():
        return pd.DataFrame(), {
            "total_pemilih": 0,
            "sudah_memilih": 0,
            "belum_memilih": 0,
            "partisipasi": 0.0,
            "total_suara": 0,
        }

    with sqlite3.connect(DB_PATH) as conn:
        kandidat_df = pd.read_sql_query(
            """
            SELECT id, nomor_urut, nama, jumlah_suara
            FROM voting_kandidat
            ORDER BY nomor_urut ASC
            """,
            conn,
        )

        stats_df = pd.read_sql_query(
            """
            SELECT
                COUNT(*) AS total_pemilih,
                SUM(CASE WHEN sudah_memilih = 1 THEN 1 ELSE 0 END) AS sudah_memilih
            FROM voting_pemilih
            """,
            conn,
        )

    total_pemilih = int(stats_df.loc[0, "total_pemilih"] or 0)
    sudah_memilih = int(stats_df.loc[0, "sudah_memilih"] or 0)
    belum_memilih = max(total_pemilih - sudah_memilih, 0)
    total_suara = int(kandidat_df["jumlah_suara"].sum()) if not kandidat_df.empty else 0
    partisipasi = (sudah_memilih / total_pemilih * 100) if total_pemilih else 0.0

    stats = {
        "total_pemilih": total_pemilih,
        "sudah_memilih": sudah_memilih,
        "belum_memilih": belum_memilih,
        "partisipasi": partisipasi,
        "total_suara": total_suara,
    }
    return kandidat_df, stats


st.sidebar.header("Kontrol Dashboard")
auto_refresh = st.sidebar.toggle("Aktifkan auto-refresh", value=True)
refresh_interval = st.sidebar.slider("Interval refresh (detik)", min_value=1, max_value=30, value=5)

if auto_refresh:
    st_autorefresh(interval=refresh_interval * 1000, key="live_count_refresh")

kandidat_df, stats = fetch_dashboard_data()

st.markdown("<div class='dashboard-title'>Live Count Pemilihan Ketua OSIS</div>", unsafe_allow_html=True)
st.markdown(
    "<div class='dashboard-subtitle'>Dashboard panitia untuk monitor/proyektor sekolah (real-time).</div>",
    unsafe_allow_html=True,
)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Pemilih", stats["total_pemilih"])
col2.metric("Sudah Memilih", stats["sudah_memilih"])
col3.metric("Belum Memilih", stats["belum_memilih"])
col4.metric("Partisipasi", f"{stats['partisipasi']:.1f}%")

st.progress(min(stats["partisipasi"] / 100, 1.0), text=f"Partisipasi saat ini: {stats['partisipasi']:.1f}%")

if stats["sudah_memilih"] != stats["total_suara"]:
    selisih = stats["sudah_memilih"] - stats["total_suara"]
    st.warning(
        f"Ada selisih data: {stats['sudah_memilih']} pemilih sudah memilih, tetapi suara kandidat yang tercatat baru {stats['total_suara']}. Selisih {selisih} ini perlu dicek."
    )
    st.info("Jika ini data dummy, Anda bisa sinkronkan hasil kandidat agar total suara sama dengan jumlah pemilih yang sudah memilih.")

if kandidat_df.empty:
    st.warning("Data kandidat belum tersedia. Tambahkan kandidat melalui admin Django.")
else:
    hasil_df = kandidat_df.copy()
    hasil_df["persentase"] = (
        hasil_df["jumlah_suara"] / max(stats["total_suara"], 1) * 100 if stats["total_suara"] else 0
    )

    bar_col, pie_col = st.columns([1.25, 1])

    with bar_col:
        bar_fig = px.bar(
            hasil_df,
            x="nama",
            y="jumlah_suara",
            color="nama",
            text="jumlah_suara",
            title="Perolehan Suara per Kandidat",
            labels={"nama": "Kandidat", "jumlah_suara": "Jumlah Suara"},
        )
        bar_fig.update_layout(showlegend=False, height=430, bargap=0.35)
        bar_fig.update_traces(textposition="outside")
        st.plotly_chart(bar_fig, use_container_width=True)

    with pie_col:
        pie_fig = px.pie(
            hasil_df,
            names="nama",
            values="jumlah_suara",
            hole=0.45,
            title="Distribusi Suara",
        )
        pie_fig.update_layout(height=430)
        st.plotly_chart(pie_fig, use_container_width=True)

    st.subheader("Tabel Ranking Kandidat")
    ranking_df = hasil_df[["nomor_urut", "nama", "jumlah_suara", "persentase"]].sort_values(
        by=["jumlah_suara", "nomor_urut"], ascending=[False, True]
    )
    ranking_df = ranking_df.rename(
        columns={
            "nomor_urut": "Nomor",
            "nama": "Nama Kandidat",
            "jumlah_suara": "Jumlah Suara",
            "persentase": "Persentase (%)",
        }
    )
    ranking_df["Persentase (%)"] = ranking_df["Persentase (%)"].round(2)
    st.dataframe(ranking_df, use_container_width=True, hide_index=True)

st.caption(
    f"Update terakhir: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')} | "
    f"Total suara tercatat: {stats['total_suara']}"
)
st.markdown(
    "<div class='footer-note'>Tips layar panitia: gunakan mode full screen browser (F11) untuk tampilan proyektor.</div>",
    unsafe_allow_html=True,
)
