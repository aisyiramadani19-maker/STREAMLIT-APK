# -*- coding: utf-8 -*-
"""
Created on Wed Jan  7 12:55:06 2026

@author: Alfauziyah
"""

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from collections import Counter
from matplotlib.lines import Line2D

# ==============================
# KONFIGURASI HALAMAN
# ==============================
st.set_page_config(
    page_title="Forecast PLTA Tahunan",
    layout="centered"
)

st.title("🌊 Forecast Debit dan Daya PLTA Tahunan")
st.caption("Visualisasi Debit Sungai dan Klasifikasi PLTA (Micro – Mini – PLTA)")

# ==============================
# SIDEBAR - INPUT USER
# ==============================
st.sidebar.header("Input Data Sungai")

nama_sungai = st.sidebar.text_input("Nama Sungai", "Cikapundung")

Q_dasar = st.sidebar.number_input(
    "Debit rata-rata sungai (m³/s)",
    min_value=0.1,
    value=80.0
)

head = st.sidebar.number_input(
    "Head / tinggi jatuh air (m)",
    min_value=1.0,
    value=50.0
)

eta = st.sidebar.slider(
    "Efisiensi sistem (η)",
    min_value=0.6,
    max_value=0.95,
    value=0.9
)

st.sidebar.markdown("---")
st.sidebar.subheader("Faktor Lingkungan")

suhu = st.sidebar.number_input("Suhu rata-rata (°C)", value=27.0)
kelembaban = st.sidebar.number_input("Kelembaban (%)", value=75.0)
curah_hujan = st.sidebar.number_input("Curah hujan (mm/bulan)", value=200.0)

# ==============================
# DATA BULAN & MUSIMAN
# ==============================
bulan = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun",
         "Jul", "Agt", "Sep", "Okt", "Nov", "Des"]

seasonal_factor = [
    1.25, 1.20, 1.15, 1.05, 0.95, 0.85,
    0.80, 0.78, 0.82, 0.95, 1.10, 1.20
]

# ==============================
# PARAMETER FISIKA
# ==============================
rho = 1000
g = 9.81

# ==============================
# KOREKSI IKLIM
# ==============================
alpha = 0.01
beta = 0.005
T_ref = 27
H_ref = 70

f_iklim = (1 - alpha * (suhu - T_ref)) * (1 + beta * (kelembaban - H_ref))
f_hujan = 1 + (curah_hujan / 3000)

# ==============================
# TOMBOL PROSES
# ==============================
if st.button("🔍 Jalankan Forecast"):

    Q_efektif = []
    P_plta = []
    kategori = []

    for sf in seasonal_factor:
        Q = Q_dasar * sf * f_iklim * f_hujan
        P = rho * g * Q * head * eta / 1000

        Q_efektif.append(Q)
        P_plta.append(P)

        if P < 100:
            kategori.append("Micro Hydro")
        elif P < 1000:
            kategori.append("Mini Hydro")
        else:
            kategori.append("PLTA")

    # ==============================
    # DATAFRAME
    # ==============================
    df = pd.DataFrame({
        "Bulan": bulan,
        "Debit Efektif (m³/s)": Q_efektif,
        "Daya PLTA (kW)": P_plta,
        "Klasifikasi": kategori
    })

    st.subheader("📋 Tabel Forecast Bulanan")
    st.dataframe(df, use_container_width=True)

    # ==============================
    # KLASIFIKASI DOMINAN
    # ==============================
    dominant = Counter(kategori).most_common(1)[0][0]
    st.success(f"Klasifikasi PLTA dominan sepanjang tahun: **{dominant}**")

    # ==============================
    # WARNA KLASIFIKASI
    # ==============================
    warna_kategori = {
        "Micro Hydro": "green",
        "Mini Hydro": "orange",
        "PLTA": "red"
    }
    warna_titik = [warna_kategori[k] for k in kategori]

    # ==============================
    # VISUALISASI
    # ==============================
    st.subheader("📈 Grafik Debit Sungai & Daya PLTA")

    plt.style.use("seaborn-v0_8-whitegrid")
    fig, ax1 = plt.subplots(figsize=(10, 4))

    # Debit
    ax1.plot(
        bulan, Q_efektif,
        color="tab:blue",
        marker="o",
        linewidth=2,
        label="Debit Sungai"
    )
    ax1.set_xlabel("Bulan")
    ax1.set_ylabel("Debit (m³/s)", color="tab:blue")
    ax1.tick_params(axis="y", labelcolor="tab:blue")

    # Daya
    ax2 = ax1.twinx()
    ax2.plot(
        bulan, P_plta,
        color="gray",
        linestyle="--",
        linewidth=1.5
    )

    for i in range(len(bulan)):
        ax2.scatter(
            bulan[i],
            P_plta[i],
            color=warna_titik[i],
            s=70,
            zorder=5
        )

    ax2.set_ylabel("Daya PLTA (kW)", color="tab:red")
    ax2.tick_params(axis="y", labelcolor="tab:red")

    # Legend klasifikasi
    legend_elements = [
        Line2D([0], [0], marker='o', color='w', label='Micro Hydro',
               markerfacecolor='green', markersize=8),
        Line2D([0], [0], marker='o', color='w', label='Mini Hydro',
               markerfacecolor='orange', markersize=8),
        Line2D([0], [0], marker='o', color='w', label='PLTA',
               markerfacecolor='red', markersize=8)
    ]
    ax2.legend(handles=legend_elements, loc="upper left")

    plt.title(f"Forecast Debit dan Daya PLTA Tahunan\nSungai {nama_sungai}")
    plt.tight_layout()

    st.pyplot(fig)
