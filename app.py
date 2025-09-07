# Simpan sebagai app.py
import streamlit as st
import pandas as pd
import plotly.express as px

# --------------------------------------------------------------------------------
# KONFIGURASI DAN LOAD DATA
# --------------------------------------------------------------------------------

# Konfigurasi Halaman (Judul Tab)
st.set_page_config(page_title="Dashboard Hasil Solar", layout="wide")

# --- Muat Data (Data yang SUDAH DIPROSES dari Colab) ---
FILE_PLOT = "data_plot_hasil.csv"
FILE_EVAL = "data_evaluasi_hasil.csv"

try:
    df_plot_full = pd.read_csv(FILE_PLOT)
    df_eval = pd.read_csv(FILE_EVAL, index_col=0) 
except FileNotFoundError:
    st.error(f"FATAL ERROR: Pastikan file '{FILE_PLOT}' dan '{FILE_EVAL}' ada di folder yang sama dengan app.py")
    st.stop()

# Ubah Tanggal kembali jadi objek datetime
df_plot_full['Tanggal'] = pd.to_datetime(df_plot_full['Tanggal'])


# --------------------------------------------------------------------------------
# SIDEBAR (FILTER KONTROL)
# --------------------------------------------------------------------------------

st.sidebar.header("Filter Dashboard")
st.sidebar.markdown("Pilih rentang tanggal dan data yang ingin ditampilkan.")

# --- Filter 1: Slicer Tanggal ---
min_date = df_plot_full['Tanggal'].min().date()
max_date = df_plot_full['Tanggal'].max().date()

selected_dates = st.sidebar.date_input(
    "Pilih Rentang Waktu:",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# Konversi kembali ke datetime untuk filtering pandas
start_time = pd.to_datetime(selected_dates[0])
end_time = pd.to_datetime(selected_dates[1])

# --- Filter 2: Kotak Centang (Permintaan Baru Anda) ---
st.sidebar.markdown("**Pilih Data untuk Ditampilkan:**")
show_actual = st.sidebar.checkbox("Tampilkan Data Aktual (Sebenarnya)", value=True)
show_multi = st.sidebar.checkbox("Tampilkan Prediksi Multivariat (Model 3)", value=True)
show_simple = st.sidebar.checkbox("Tampilkan Prediksi Sederhana (Model 1)", value=False) # Defaultnya mati agar rapi


# --------------------------------------------------------------------------------
# HALAMAN UTAMA (Main Page)
# --------------------------------------------------------------------------------

# --- JUDUL UTAMA ---
st.title("☀️ Dashboard Hasil Prediksi Solar Output")
st.markdown("Dashboard interaktif untuk membandingkan model prediksi dengan data aktual.")

# --- 1. Tampilkan Hasil Evaluasi (Tidak Berubah) ---
st.header("Hasil Evaluasi Model")
st.markdown("Perbandingan error model (data diambil dari file evaluasi):")
st.dataframe(df_eval.round(4))

# --- 2. Tampilkan Grafik Interaktif (Logika Baru yang Dinamis) ---
st.header("Grafik Prediksi vs Aktual (Dinamis)")

# Filter DataFrame berdasarkan pilihan Sidebar (Slicer Tanggal)
df_filtered = df_plot_full[
    (df_plot_full['Tanggal'] >= start_time) & (df_plot_full['Tanggal'] <= end_time)
]

# Buat daftar kolom yang akan di-plot berdasarkan kotak centang
value_vars_to_plot = []
if show_actual:
    value_vars_to_plot.append('Solar_Output_MWh')
if show_multi:
    value_vars_to_plot.append('Prediksi_Output_Multi')
if show_simple:
    value_vars_to_plot.append('Prediksi_Output_Irrad')

# Cek apakah ada data yang dipilih. Jika tidak, tampilkan peringatan.
if not value_vars_to_plot:
    st.warning("Silakan pilih setidaknya satu seri data (centang) di sidebar untuk ditampilkan.")
else:
    # "Melt" dataframe HANYA dengan kolom yang dipilih di checkbox
    df_plotly_melted = df_filtered.melt(
        id_vars=['Tanggal'], 
        value_vars=value_vars_to_plot, # Ini sekarang dinamis berdasarkan pilihan Anda
        var_name='Tipe Data',       
        value_name='Output (MWh)'  
    )
    
    # Buat pemetaan nama untuk legenda yang lebih rapi
    legend_rename_map = {
        'Solar_Output_MWh': 'Data Aktual',
        'Prediksi_Output_Multi': 'Prediksi (Multivariat)',
        'Prediksi_Output_Irrad': 'Prediksi (Sederhana)'
    }
    
    # Ganti nama di kolom 'Tipe Data' sebelum diplot
    df_plotly_melted['Tipe Data'] = df_plotly_melted['Tipe Data'].replace(legend_rename_map)

    # Buat gambar Plotly (sekarang dinamis berdasarkan data yang di-melt)
    fig = px.line(
        df_plotly_melted,
        x='Tanggal',
        y='Output (MWh)',
        color='Tipe Data', # Plotly otomatis membuat garis berdasarkan kolom ini
        markers=True,       
        title="Perbandingan Output Aktual vs. Prediksi Model (Berdasarkan Waktu)"
    )
    
    st.plotly_chart(fig, use_container_width=True) # Tampilkan chart

# --- 3. Tampilkan Data Mentah (DIBUAT DINAMIS) ---
cols_to_show_in_table = ['Tanggal'] + value_vars_to_plot

with st.expander("Lihat Data Mentah Hasil (Telah Difilter Sesuai Pilihan)"):
    
    # Cek lagi jika tidak ada yang dipilih (sama seperti logika plot)
    if not value_vars_to_plot:
        st.write("Tidak ada data yang dipilih untuk ditampilkan di tabel.")
    else:
        # Tampilkan HANYA kolom yang dipilih (cols_to_show_in_table) 
        # dari dataframe yang sudah difilter tanggal (df_filtered)
        st.dataframe(df_filtered[cols_to_show_in_table])