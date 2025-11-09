import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import google.generativeai as genai
import os
from dotenv import load_dotenv
import io
import base64
from datetime import datetime

# --- LIBRARY BARU UNTUK API ---
import requests  # Untuk memanggil HTTP API
import jwt       # Untuk decode token di sisi frontend
# --- psycopg2 DIHAPUS ---
# ------------------------------

# --- Konfigurasi Halaman (Diambil dari Dashboard) ---
st.set_page_config(
    page_title="Dashboard DBD Jawa Barat",
    page_icon="🦟",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- 👑 KONFIGURASI BARU 👑 ---
API_BASE_URL = "http://127.0.0.1:5000" # URL Backend API Yang Mulia

# --- KONFIGURASI DATABASE DIHAPUS ---
# -----------------------------------

# --- CUSTOM CSS (Global untuk kedua halaman) ---
# (Tidak ada perubahan, kode CSS Yang Mulia disalin penuh)
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    * {
        font-family: 'Inter', sans-serif;
    }
    
    /* Hide Streamlit branding */
    MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    .stDeployButton {display: none;}
    
    /* Main Container */
    .main {
        background: #f5f7fa; /* Aturan dasar Anda */
    }
    
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1400px;
    }
    
    /* Header */
    .main-header {
        font-size: 2.5rem;
        color: #1e293b; /* Aturan dasar Anda */
        text-align: center;
        font-weight: 700;
        margin-bottom: 0.5rem;
        letter-spacing: -0.5px;
    }
    
    .subtitle {
        text-align: center;
        color: #64748b; /* Aturan dasar Anda */
        font-size: 1rem;
        margin-bottom: 2rem;
    }
    
    /* Metric Cards */
    .stMetric {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        border: 1px solid #e2e8f0;
    }
    
    .stMetric label {
        color: #64748b !important;
        font-weight: 500 !important;
        font-size: 0.875rem !important;
    }
    
    .stMetric [data-testid="stMetricValue"] {
        color: #1e293b !important;
        font-size: 1.75rem !important;
        font-weight: 700 !important;
    }
    
    /* Tabs */
    .stTabs {
        margin-top: 1rem;
    }
    
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: #f8fafc;
        border-radius: 10px;
        padding: 6px;
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 0.625rem 1.25rem;
        font-weight: 500;
        font-size: 0.9375rem;
        transition: all 0.2s ease;
        color: #4b5563; /* <-- PERBAIKAN: Menambahkan warna default */
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        background: #e2e8f0;
    }
    
    .stTabs [aria-selected="true"] {
        background: #667eea !important;
        color: white !important;
    }
    
    /* Buttons */
    .stButton > button {
        background: #667eea;
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.625rem 1.5rem;
        font-weight: 600;
        font-size: 0.9375rem;
        transition: all 0.2s ease;
    }
    
    .stButton > button:hover {
        background: #5568d3;
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
    }
    
    /* Tombol sekunder (misal Hapus di Admin) */
    .stButton > button:not([kind="primary"]) {
        background: white;
        color: #4b5563;
        border: 1px solid #d1d5db;
    }
    
    .stButton > button:not([kind="primary"]):hover {
        background: #f9fafb;
        border-color: #b0b8c1;
        box-shadow: none;
    }
    
    /* Info Boxes */
    .stInfo {
        background: #eff6ff;
        border-left: 4px solid #3b82f6;
        border-radius: 8px;
        padding: 1rem;
    }
    
    .stSuccess {
        background: #f0fdf4;
        border-left: 4px solid #22c55e;
        border-radius: 8px;
        padding: 1rem;
    }
    
    .stWarning {
        background: #fffbeb;
        border-left: 4px solid #f59e0b;
        border-radius: 8px;
        padding: 1rem;
    }
    
    .stError {
        background: #fef2f2;
        border-left: 4px solid #ef4444;
        border-radius: 8px;
        padding: 1rem;
    }
    
    /* Dataframe & Data Editor */
    .stDataFrame, .stDataEditor {
        border-radius: 8px;
        overflow: hidden;
        border: 1px solid #e2e8f0;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: #1e293b !important;
    }
    
    /* ... semua aturan sidebar Anda lainnya (tetap sama) ... */
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span:not([class*="baseweb"]):not([class*="st"]),
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] h4,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] strong,
    [data-testid="stSidebar"] small {
        color: white !important;
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] span,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] div,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h1,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h3,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h4 {
        color: white !important;
    }
    [data-testid="stSidebar"] .stSelectbox label,
    [data-testid="stSidebar"] .stMultiSelect label,
    [data-testid="stSidebar"] .stFileUploader label {
        color: white !important;
        font-weight: 500;
    }
    [data-testid="stSidebar"] .stButton > button {
        background: rgba(255,255,255,0.1) !important;
        color: white !important;
        border: 1px solid rgba(255,255,255,0.2) !important;
        font-size: 0.875rem !important;
        padding: 0.5rem 0.75rem !important;
        border-radius: 6px !important;
    }
    [data-testid="stSidebar"] .stButton > button[kind="secondary"] {
        padding: 0.625rem 1.5rem !important;
        font-size: 0.9375rem !important;
        font-weight: 600 !important;
    }
    [data-testid="stSidebar"] .stButton > button:hover {
        background: rgba(255,255,255,0.15) !important;
    }
    [data-testid="stSidebar"] .stSelectbox > div > div,
    [data-testid="stSidebar"] .stMultiSelect > div > div {
        background: rgba(59, 130, 246, 0.3) !important;
        border: 1px solid rgba(59, 130, 246, 0.5) !important;
        color: white !important;
        border-radius: 6px !important;
    }
    [data-testid="stSidebar"] .stSelectbox > div > div:hover,
    [data-testid="stSidebar"] .stMultiSelect > div > div:hover {
        background: rgba(59, 130, 246, 0.4) !important;
        border-color: rgba(59, 130, 246, 0.6) !important;
    }
    [data-testid="stSidebar"] .stSelectbox > div > div:focus,
    [data-testid="stSidebar"] .stMultiSelect > div > div:focus {
        background: rgba(59, 130, 246, 0.4) !important;
        border-color: rgba(59, 130, 246, 0.7) !important;
    }
    [data-testid="stSidebar"] .stSelectbox > div > div > div,
    [data-testid="stSidebar"] .stMultiSelect > div > div > div {
        color: white !important;
    }
    [data-testid="stSidebar"] .stTextInput > div > div > input {
        background: rgba(59, 130, 246, 0.3) !important;
        border: 1px solid rgba(59, 130, 246, 0.5) !important;
        color: white !important;
        border-radius: 6px !important;
    }
    [data-testid="stSidebar"] .stTextInput > div > div > input:focus {
        background: rgba(59, 130, 246, 0.4) !important;
        border-color: rgba(59, 130, 246, 0.7) !important;
    }
    [data-testid="stSidebar"] .stTextInput > div > div > input::placeholder {
        color: rgba(255,255,255,0.6) !important;
    }
    [data-testid="stSidebar"] .stMultiSelect [data-baseweb="tag"] {
        background: rgba(59, 130, 246, 0.4) !important;
        color: white !important;
        border: 1px solid rgba(59, 130, 246, 0.6) !important;
    }
    [data-testid="stSidebar"] .stFileUploader {
        background: rgba(255,255,255,0.05) !important;
        border: 2px dashed rgba(255,255,255,0.3) !important;
        border-radius: 8px !important;
    }
    [data-testid="stSidebar"] .stFileUploader [data-testid="stMarkdownContainer"] {
        color: white !important;
    }
    [data-testid="stSidebar"] .stInfo,
    [data-testid="stSidebar"] .stSuccess,
    [data-testid="stSidebar"] .stWarning,
    [data-testid="stSidebar"] .stError {
        background: rgba(255,255,255,0.1) !important;
        color: white !important;
    }
    [data-testid="stSidebar"] .stInfo *,
    [data-testid="stSidebar"] .stSuccess *,
    [data-testid="stSidebar"] .stWarning *,
    [data-testid="stSidebar"] .stError * {
        color: white !important;
    }
    [data-testid="stSidebar"]::-webkit-scrollbar {
        width: 6px;
    }
    [data-testid="stSidebar"]::-webkit-scrollbar-thumb {
        background: rgba(255,255,255,0.2);
        border-radius: 3px;
    }
    
    /* --- AWAL PERBAIKAN: PAKSA LIGHT MODE --- */
    [data-theme="dark"] .main {
        background: #f5f7fa !important;
    }
    
    [data-theme="dark"] .main-header {
        color: #1e293b !important;
    }
    
    [data-theme="dark"] .subtitle {
        color: #64748b !important;
    }
    
    [data-theme="dark"] .main [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] li,
    [data-testid="stMarkdownContainer"] h1,
    [data-testid="stMarkdownContainer"] h2,
    [data-testid="stMarkdownContainer"] h3,
    [data-testid="stMarkdownContainer"] h4,
    [data-testid="stMarkdownContainer"] {
        color: #1e293b !important;
    }

    [data-theme="dark"] .stDataFrame {
        color: #1e293b !important;
    }
    [data-theme="dark"] .stDataFrame [data-testid="stDataGridColHeader"] div {
        color: #1e293b !important;
    }
    [data-theme="dark"] .stDataFrame [data-testid="stDataGridCell"] {
         color: #1e293b !important;
    }

    [data-theme="dark"] .stDataEditor {
        background: #ffffff !important;
        color: #1e293b !important;
    }
    [data-theme="dark"] .stDataEditor [data-testid="stDataGridCell"] {
         color: #1e293b !important;
    }
    [data-testid="stDataEditor"] [data-testid="stDataGridColHeader"] div {
        color: #1e293b !important;
    }
    
    [data-theme="dark"] .stTabs [data-baseweb="tab-list"] {
        background: #f8fafc !important;
    }
    [data-theme="dark"] .stTabs [data-baseweb="tab"]:not([aria-selected="true"]) {
        color: #4b5563 !important; 
    }
    [data-theme="dark"] .stTabs [data-baseweb="tab"]:not([aria-selected="true"]):hover {
        background: #e2e8f0 !important;
        color: #1e293b !important;
    }
    /* --- AKHIR PERBAIKAN --- */
    
    </style>
""", unsafe_allow_html=True)


# --- FUNGSI HELPER BARU (API-Driven) ---

# --- FUNGSI get_db_connection_for_frontend() DIHAPUS ---

@st.cache_data(ttl=600) # Cache data selama 10 menit
def load_data():
    """
    Load data dari API Backend.
    Ini adalah endpoint GUEST, jadi tidak perlu token.
    """
    try:
        # Panggil endpoint /kasus_dbd (yang mengambil semua data)
        response = requests.get(f"{API_BASE_URL}/kasus_dbd")
        if response.status_code == 200:
            df = pd.DataFrame(response.json())
            
            # Validasi kolom yang diperlukan
            required_columns = ['kode_provinsi', 'nama_provinsi', 'kode_kabupaten_kota', 
                                'nama_kabupaten_kota', 'jumlah_kasus', 'satuan', 'tahun']
            
            if df.empty:
                return create_empty_df() # Kembalikan df kosong jika tidak ada data

            if not all(col in df.columns for col in required_columns):
                st.error(f"Data API tidak memiliki kolom: {', '.join(required_columns)}")
                return None

            # Konversi tipe data (penting untuk filter)
            df['jumlah_kasus'] = pd.to_numeric(df['jumlah_kasus'], errors='coerce')
            df['tahun'] = pd.to_numeric(df['tahun'], errors='coerce')
            df['kode_kabupaten_kota'] = df['kode_kabupaten_kota'].astype(str)
            
            return df
        else:
            st.error(f"Gagal mengambil data dari API (Status: {response.status_code}): {response.text}")
            return create_empty_df()
            
    except requests.exceptions.ConnectionError:
        st.error(f"Koneksi ke API Backend ({API_BASE_URL}) gagal. Pastikan backend sudah berjalan.")
        return create_empty_df()
    except Exception as e:
        st.error(f"Error saat memuat data: {str(e)}")
        return create_empty_df()

@st.cache_data(ttl=60) # Cache log selama 1 menit
def load_logs(token):
    """Memuat semua log dari API Backend."""
    headers = {"Authorization": f"Bearer {token}"}
    try:
        response = requests.get(f"{API_BASE_URL}/admin/logs", headers=headers)
        if response.status_code == 200:
            data = response.json()
            if data:
                return pd.DataFrame(data)
            else:
                return create_empty_log_df()
        else:
            st.error(f"Gagal mengambil log (Status: {response.status_code}): {response.json().get('error', response.text)}")
            return create_empty_log_df()
    except Exception as e:
        st.error(f"Error saat memuat log: {e}")
        return create_empty_log_df()

def check_login(username, password):
    """Memeriksa kredensial pengguna via API & membaca region code DARI TOKEN."""
    try:
        # 1. Panggil API Login
        payload = {"username": username, "password": password}
        response = requests.post(f"{API_BASE_URL}/login", json=payload)
        
        if response.status_code == 200:
            data = response.json()
            token = data['token']
            
            # 2. Decode token (tanpa verifikasi, hanya untuk baca)
            decoded = jwt.decode(token, options={"verify_signature": False})
            role = decoded['role']
            user_id = decoded['user_id']
            username = decoded['username']
            
            # --- PERUBAHAN DI SINI ---
            # Ambil region_code langsung dari token
            region_kode_from_token = decoded.get('region_kode') # .get() aman jika key tidak ada
            region_code = str(region_kode_from_token) if region_kode_from_token is not None else None
            # --- AKHIR PERUBAHAN ---

            return True, token, role, username, region_code
        else:
            # Login gagal (misal: 401 Unauthorized)
            return False, None, None, None, None
            
    except requests.exceptions.ConnectionError:
        st.error(f"Koneksi ke API Login ({API_BASE_URL}/login) gagal. Pastikan backend sudah berjalan.")
        return False, None, None, None, None
    except Exception as e:
        st.error(f"Error saat login: {e}")
        return False, None, None, None, None

def perform_logout():
    """Membersihkan session state untuk logout (logging tidak diperlukan)."""
    st.session_state.logged_in = False
    st.session_state.role = None
    st.session_state.username = None
    st.session_state.region_code = None
    st.session_state.token = None # Hapus token
    st.cache_data.clear() # Hapus cache data
    st.rerun()

def create_empty_df():
    """Membuat DataFrame kosong jika API gagal."""
    return pd.DataFrame(columns=[
        'id', 'kode_provinsi', 'nama_provinsi', 'kode_kabupaten_kota', 
        'nama_kabupaten_kota', 'jumlah_kasus', 'satuan', 'tahun'
    ])
    
def create_empty_log_df():
    """Membuat DataFrame log kosong jika API gagal."""
    return pd.DataFrame(columns=["id", "log_time", "user_id", "ip_address", "action_type", "status", "target_table", "record_identifier", "details"])

# --- FUNGSI HELPER (Dashboard Visuals & AI) ---
# (Semua fungsi ini tidak berubah, karena beroperasi pada DataFrame)
def analyze_data(df):
    """Analisis statistik dasar dari data (dari skrip dashboard)."""
    analysis = {
        'total_kasus': df['jumlah_kasus'].sum(),
        'rata_rata_kasus': df['jumlah_kasus'].mean(),
        'provinsi_count': df['nama_provinsi'].nunique(),
        'kabkot_count': df['nama_kabupaten_kota'].nunique(),
        'tahun_range': (df['tahun'].min(), df['tahun'].max())
    }
    return analysis

def get_ai_insights(df, api_key):
    """Generate AI insights menggunakan Google Gemini (dari skrip dashboard)."""
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-1.5-flash') 
        
        tahun_list = sorted(df['tahun'].unique())
        if not tahun_list: # Jika df kosong
             return "Tidak ada data untuk dianalisis."
             
        trend_tahunan = df.groupby('tahun')['jumlah_kasus'].sum().to_dict()
        if len(tahun_list) > 1:
            kasus_awal = trend_tahunan.get(tahun_list[0], 0)
            kasus_akhir = trend_tahunan.get(tahun_list[-1], 0)
            growth_rate = ((kasus_akhir - kasus_awal) / kasus_awal * 100) if kasus_awal > 0 else 0
        else:
            growth_rate = 0
        
        kabkot_stats = df.groupby('nama_kabupaten_kota')['jumlah_kasus'].agg(['sum', 'mean', 'std']).round(2)
        top_5_kabkot = kabkot_stats.nlargest(5, 'sum')['sum'].to_dict()
        
        kabkot_growth = {}
        for kabkot in df['nama_kabupaten_kota'].unique():
            kabkot_data = df[df['nama_kabupaten_kota'] == kabkot].groupby('tahun')['jumlah_kasus'].sum()
            if len(kabkot_data) > 1:
                growth = ((kabkot_data.iloc[-1] - kabkot_data.iloc[0]) / kabkot_data.iloc[0] * 100) if kabkot_data.iloc[0] > 0 else 0
                kabkot_growth[kabkot] = round(growth, 2)
        
        std_dev_nasional = df.groupby('tahun')['jumlah_kasus'].sum().std()
        
        summary_data = {
            'total_kasus': int(df['jumlah_kasus'].sum()),
            'periode': f"{tahun_list[0]} - {tahun_list[-1]}",
            'jumlah_tahun': len(tahun_list),
            'growth_rate_provinsi': round(growth_rate, 2),
            'rata_rata_kasus_per_tahun': round(df.groupby('tahun')['jumlah_kasus'].sum().mean(), 2),
            'std_dev_provinsi': round(std_dev_nasional, 2),
            'trend_tahunan': trend_tahunan,
            'top_5_kabkot': top_5_kabkot,
            'kabkot_growth': kabkot_growth,
            'jumlah_kabkot': df['nama_kabupaten_kota'].nunique()
        }
        
        prompt = f"""
Sebagai ahli epidemiologi dan data scientist, lakukan analisis komprehensif terhadap data DBD Jawa Barat berikut:
DATA SUMMARY (PROVINSI JAWA BARAT)
STATISTIK DASAR:
- Total Kasus: {summary_data['total_kasus']:,} kasus
- Periode: {summary_data['periode']}
- Jumlah Kabupaten/Kota: {summary_data['jumlah_kabkot']} kab/kota
- Growth Rate Jawa Barat: {summary_data['growth_rate_provinsi']}%
- Rata-rata Kasus per Tahun: {summary_data['rata_rata_kasus_per_tahun']:,}
- Standar Deviasi: {summary_data['std_dev_provinsi']:,.0f}
TREND TAHUNAN (JAWA BARAT):
{summary_data['trend_tahunan']}
TOP 5 KABUPATEN/KOTA (Total Kasus):
{summary_data['top_5_kabkot']}
GROWTH RATE PER KABUPATEN/KOTA (%):
{summary_data['kabkot_growth']}
Berikan analisis dalam 4 JENIS ANALYTICS berikut dalam Bahasa Indonesia:
1.  **[📊 DESCRIPTIVE ANALYTICS: Apa yang Terjadi?]**
    * Ringkas kondisi umum DBD di Jawa Barat berdasarkan statistik dasar.
    * Identifikasi tahun puncak dan tahun terendah.
    * Sebutkan 3-5 kabupaten/kota dengan beban kasus *tertinggi*.
2.  **[🔍 DIAGNOSTIC ANALYTICS: Mengapa Ini Terjadi?]**
    * Berikan 2-3 hipotesis (kemungkinan alasan) mengapa kabupaten/kota (sebutkan nama) memiliki kasus tertinggi (misal: kepadatan penduduk, sanitasi, mobilitas).
    * Analisis tren (growth rate) provinsi. Jika naik, mengapa? Jika turun, mengapa?
    * Apakah ada variabilitas (standar deviasi) yang tinggi antar tahun? Apa kemungkinan penyebabnya (misal: siklus iklim, El Nino/La Nina)?
3.  **[🔮 PREDICTIVE ANALYTICS: Apa yang Mungkin Terjadi?]**
    * Berdasarkan tren, proyeksikan apa yang mungkin terjadi di tahun berikutnya (secara kualitatif, misal: "cenderung meningkat jika...").
    * Kabupaten/kota mana yang berisiko mengalami lonjakan kasus?
4.  **[💡 PRESCRIPTIVE ANALYTICS: Apa yang Harus Kita Lakukan?]**
    * Berikan 3-5 rekomendasi *actionable* dan *spesifik* untuk pemerintah Jawa Barat.
    * Contoh: "1. Alokasikan 60% sumber daya fogging ke [Nama Kab/Kota Top 3]..."
    * Contoh: "2. Lakukan audit sanitasi di [Nama Kab/Kota dengan growth rate tertinggi]..."
PENTING: 
- Gunakan data KONKRET dari summary di atas
- Berikan ANGKA dan PERSENTASE spesifik
- Sebutkan NAMA KABUPATEN/KOTA spesifik
- Buat rekomendasi yang ACTIONABLE dan MEASURABLE
- Prioritaskan berdasarkan URGENCY dan IMPACT
- Gunakan Bahasa Indonesia yang JELAS dan PROFESIONAL
- Format jawaban menggunakan markdown (bold, bullet points)
"""
        
        response = model.generate_content(prompt)
        return response.text
    
    except Exception as e:
        return f"Error saat menghasilkan AI insights: {str(e)}\n\nPastikan API Key Gemini sudah diset dengan benar."

def create_trend_chart(df, selected_kabkots=None):
    """Membuat grafik trend kasus DBD per tahun per kab/kota."""
    if selected_kabkots:
        df_filtered = df[df['nama_kabupaten_kota'].isin(selected_kabkots)]
    else:
        df_filtered = df
    
    if df_filtered.empty:
        return go.Figure().update_layout(title="Tidak ada data untuk ditampilkan")

    trend_data = df_filtered.groupby(['tahun', 'nama_kabupaten_kota'])['jumlah_kasus'].sum().reset_index()
    
    fig = px.bar(
        trend_data,
        x='tahun',
        y='jumlah_kasus',
        color='nama_kabupaten_kota',
        title='Trend Kasus DBD per Tahun per Kabupaten/Kota',
        labels={'jumlah_kasus': 'Jumlah Kasus', 'tahun': 'Tahun', 'nama_kabupaten_kota': 'Kabupaten/Kota'},
        barmode='group',
        height=500
    )
    
    fig.update_layout(
        xaxis=dict(tickmode='linear'),
        hovermode='closest', 
        legend=dict(orientation="v", yanchor="top", y=1, xanchor="left", x=1.02)
       )
    
    return fig

def create_heatmap(df):
    """Membuat heatmap kasus DBD per kabupaten/kota."""
    if df.empty:
        return go.Figure().update_layout(title="Tidak ada data untuk ditampilkan")
        
    top_kabkot = df.groupby('nama_kabupaten_kota')['jumlah_kasus'].sum().nlargest(15).index
    df_filtered = df[df['nama_kabupaten_kota'].isin(top_kabkot)]
    
    if df_filtered.empty:
        return go.Figure().update_layout(title="Tidak ada data untuk heatmap")

    heatmap_data = df_filtered.pivot_table(
        values='jumlah_kasus',
        index='nama_kabupaten_kota',
        columns='tahun',
        aggfunc='sum',
        fill_value=0
    )
    
    fig = px.imshow(
        heatmap_data,
        labels=dict(x="Tahun", y="Kabupaten/Kota", color="Jumlah Kasus"),
        title="Heatmap Kasus DBD per Kabupaten/Kota (Top 15)",
        aspect="auto",
        color_continuous_scale="Reds",
        height=600
    )
    
    fig.update_xaxes(side="bottom")
    
    return fig

def export_to_csv(df):
    """Export dataframe ke CSV (dari skrip dashboard)."""
    return df.to_csv(index=False).encode('utf-8')

def export_figure_to_png(fig):
    """Export plotly figure ke PNG (dari skrip dashboard)."""
    img_bytes = fig.to_image(format="png", width=1200, height=800)
    return img_bytes


# --- FUNGSI RENDER HALAMAN ---

def render_dashboard():
    """
    Render seluruh halaman Dashboard Interaktif (dari dashboard.py).
    """
    
    st.markdown("""
    <div style='text-align: center; margin-bottom: 2rem; padding: 2rem 0;'>
        <h1 class="main-header">🦟 Dashboard DBD Jawa Barat</h1>
        <p class="subtitle">Business Intelligence untuk Analisis Demam Berdarah Dengue</p>
    </div>
    """, unsafe_allow_html=True)
    
    # --- Sidebar Dashboard ---
    
    st.sidebar.markdown("""
    <div style='text-align: center; padding: 1.5rem 0; margin-bottom: 1.5rem; border-bottom: 1px solid rgba(255,255,255,0.2);'>
        <h2 style='color: white; margin: 0; font-size: 1.25rem; font-weight: 600;'>Kontrol Panel</h2>
        <p style='color: rgba(255,255,255,0.7); font-size: 0.875rem; margin: 0.5rem 0 0 0;'>Filter Data</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.sidebar.markdown("### 📁 Sumber Data", unsafe_allow_html=True)
    
    df = load_data()
    
    if df is None or df.empty:
        st.sidebar.error("❌ Data tidak ditemukan atau kosong.")
        st.error("Gagal memuat data dari API. Pastikan backend berjalan dan terisi data.")
        st.stop()
    else:
        st.sidebar.info(f"Menggunakan data terpusat:\n`{API_BASE_URL}`")
        st.sidebar.success("✅ Data berhasil dimuat")
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 🔍 Filter Data", unsafe_allow_html=True)
    
    years = sorted(df['tahun'].unique())
    st.sidebar.markdown("**📅 Tahun**")
    selected_years = st.sidebar.multiselect(
        "Pilih Tahun",
        options=years,
        default=years,
        label_visibility="collapsed"
    )
    
    if len(years) > 1:
        col_yr1, col_yr2 = st.sidebar.columns(2)
        with col_yr1:
            if st.sidebar.button("📊 Semua", use_container_width=True, key="all_years_btn"):
                selected_years = years
                st.rerun()
        with col_yr2:
            if st.sidebar.button("📈 Terbaru", use_container_width=True, key="latest_year_btn"):
                selected_years = [years[-1]]
                st.rerun()
    
    kabkots = sorted(df['nama_kabupaten_kota'].unique())
    st.sidebar.markdown("**🗺️ Kabupaten/Kota**")
    selected_kabkots = st.sidebar.multiselect(
        "Pilih Kabupaten/Kota",
        options=kabkots,
        default=kabkots,
        label_visibility="collapsed"
    )
    
    if len(kabkots) > 1:
        col_pr1, col_pr2 = st.sidebar.columns(2)
        with col_pr1:
            if st.sidebar.button("🌏 Semua", use_container_width=True, key="all_kabkots_btn"):
                selected_kabkots = kabkots
                st.rerun()
        with col_pr2:
            top_3_kabkot = df.groupby('nama_kabupaten_kota')['jumlah_kasus'].sum().nlargest(3).index.tolist()
            if st.sidebar.button("🔥 Top 3", use_container_width=True, key="top_kabkots_btn"):
                selected_kabkots = top_3_kabkot
                st.rerun()
    
    df_filtered = df[
        (df['tahun'].isin(selected_years)) &
        (df['nama_kabupaten_kota'].isin(selected_kabkots))
    ]
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 🔒 Akun", unsafe_allow_html=True)
    st.sidebar.write(f"Login sebagai: **{st.session_state.username}**")
    if st.sidebar.button("Logout", use_container_width=True, type="secondary", key="dashboard_logout"):
        perform_logout()

    
    # --- Main Content Dashboard ---
    if not df_filtered.empty:
        tab1, tab2, tab3, tab4 = st.tabs([
            "📊 Overview & Summary",
            "📈 Visualisasi & Analisis",
            "🤖 AI Insights & Rekomendasi",
            "💾 Export Data"
        ])
        
        with tab1:
            st.header("📊 Overview Data DBD")
            analysis = analyze_data(df_filtered)
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Kasus", f"{int(analysis['total_kasus']):,}")
            with col2:
                st.metric("Rata-rata Kasus", f"{analysis['rata_rata_kasus']:.1f}")
            with col3:
                st.metric("Jumlah Kab/Kota", analysis['kabkot_count'])
            
            st.markdown("---")
            st.subheader("📋 Tabel Summary Data")
            summary_df = df_filtered.groupby(['nama_kabupaten_kota', 'tahun']).agg({
                'jumlah_kasus': ['sum', 'mean', 'count'],
            }).round(2)
            summary_df.columns = ['Total Kasus', 'Rata-rata Kasus', 'Jumlah Record']
            summary_df = summary_df.reset_index()
            st.dataframe(summary_df, use_container_width=True, height=400)
            
            st.markdown("---")
            st.subheader("🏆 Ranking Wilayah")
            st.write("**Top 10 Kabupaten/Kota**")
            top_kabkots_table = df_filtered.groupby('nama_kabupaten_kota')['jumlah_kasus'].sum().nlargest(10).reset_index()
            top_kabkots_table.columns = ['Kabupaten/Kota', 'Total Kasus']
            top_kabkots_table.insert(0, 'Rank', range(1, len(top_kabkots_table) + 1))
            st.dataframe(top_kabkots_table, use_container_width=True, hide_index=True)
            
        with tab2:
            st.header("📈 Visualisasi Data DBD")
            
            st.subheader("📊 Trend Kasus DBD per Tahun")
            trend_fig = create_trend_chart(df_filtered, None)
            st.plotly_chart(trend_fig, use_container_width=True)
            
            st.markdown("---")
            st.subheader("📈 Trend Total Jawa Barat")
            national_trend = df_filtered.groupby('tahun')['jumlah_kasus'].sum().reset_index()
            fig_national = px.line(
                national_trend, x='tahun', y='jumlah_kasus',
                title='Trend Kasus DBD Jawa Barat',
                labels={'jumlah_kasus': 'Total Kasus', 'tahun': 'Tahun'},
                markers=True
            )
            fig_national.update_traces(line_color='#667eea', line_width=3)
            st.plotly_chart(fig_national, use_container_width=True)
            
            st.markdown("---")
            st.subheader("🔥 Heatmap Kasus DBD")
            st.info("Heatmap menampilkan 15 kabupaten/kota dengan kasus tertinggi dalam data yang terfilter.")
            heatmap_fig = create_heatmap(df_filtered)
            st.plotly_chart(heatmap_fig, use_container_width=True)
            
            st.markdown("---")
            st.subheader("🥧 Distribusi Kasus per Kabupaten/Kota")
            kabkot_dist = df_filtered.groupby('nama_kabupaten_kota')['jumlah_kasus'].sum().reset_index()
            fig_pie = px.pie(
                kabkot_dist,
                values='jumlah_kasus',
                names='nama_kabupaten_kota',
                title='Proporsi Kasus DBD per Kabupaten/Kota'
            )
            st.plotly_chart(fig_pie, use_container_width=True)
        
        with tab3:
            st.header("🤖 AI-Powered Analytics Dashboard")
            st.info("""
            **Powered by Google Gemini 1.5 Flash** - AI akan menganalisis data dan memberikan:
            - 📊 **Descriptive Analytics**: Kondisi saat ini
            - 🔍 **Diagnostic Analytics**: Penyebab masalah
            - 🔮 **Predictive Analytics**: Prediksi masa depan
            - 💡 **Prescriptive Analytics**: Rekomendasi actionable
            """)
            st.markdown("---")
            
            load_dotenv()
            api_key = os.getenv('GEMINI_API_KEY', '')
            
            if not api_key:
                st.warning("""
                ⚠️ **API Key Gemini belum di-set!**
                Silakan set environment variable `GEMINI_API_KEY` terlebih dahulu.
                (Contoh: Buat file .env dan isi `GEMINI_API_KEY=your_api_key_here`)
                Dapatkan API Key di: https://aistudio.google.com/app/apikey
                """)
            
            st.subheader("📊 Data yang Akan Dianalisis")
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Records", f"{len(df_filtered):,}")
            with col2:
                st.metric("Kab/Kota", df_filtered['nama_kabupaten_kota'].nunique())
            with col3:
                st.metric("Periode", f"{df_filtered['tahun'].min()}-{df_filtered['tahun'].max()}")
            with col4:
                st.metric("Total Kasus", f"{df_filtered['jumlah_kasus'].sum():,.0f}")
            
            st.markdown("---")
            
            generate_btn = st.button("🚀 Generate 4 Analytics Insights", type="primary", use_container_width=True)
            
            if st.button("🔄 Reset", use_container_width=True):
                if 'ai_insights' in st.session_state:
                    del st.session_state['ai_insights']
                st.success("✅ Insights berhasil di-reset!")
                st.rerun()
            
            if generate_btn:
                if not api_key:
                    st.error("❌ **API Key Belum Diisi!** Silakan set environment variable `GEMINI_API_KEY`.")
                else:
                    with st.spinner("🧠 Gemini AI sedang menganalisis data Anda... (Ini mungkin memakan waktu 30-60 detik)"):
                        try:
                            insights = get_ai_insights(df_filtered, api_key)
                            st.success("✅ Analisis Selesai! Scroll ke bawah untuk melihat hasil.")
                            st.markdown('<div class="insight-box">', unsafe_allow_html=True)
                            st.markdown("## 🎯 AI-Generated Analytics Insights")
                            st.markdown(insights)
                            st.markdown('</div>', unsafe_allow_html=True)
                            st.session_state['ai_insights'] = insights
                        except Exception as e:
                            st.error(f"❌ **Error saat generate insights:**\n{str(e)}")
            
            if 'ai_insights' in st.session_state:
                st.markdown("---")
                st.markdown("### 📌 Analytics Results (Tersimpan)")
                st.markdown('<div class="insight-box">', unsafe_allow_html=True)
                st.markdown(st.session_state['ai_insights'])
                st.markdown('</div>', unsafe_allow_html=True)
            
            st.markdown("---")
            st.markdown("### 📊 Analisis Statistik Otomatis")
            col1, col2 = st.columns(2)
            with col1:
                st.write("**📈 Trend Tahunan (Jawa Barat)**")
                yearly_trend = df_filtered.groupby('tahun')['jumlah_kasus'].sum()
                if len(yearly_trend) > 1:
                    pct_change = ((yearly_trend.iloc[-1] - yearly_trend.iloc[0]) / yearly_trend.iloc[0] * 100)
                    trend_direction = "meningkat" if pct_change > 0 else "menurun"
                    st.write(f"- Kasus DBD {trend_direction} sebesar **{abs(pct_change):.1f}%** dari tahun {yearly_trend.index[0]} ke {yearly_trend.index[-1]}")
                    st.write(f"- Total kasus tahun {yearly_trend.index[-1]}: **{yearly_trend.iloc[-1]:,.0f} kasus**")
            with col2:
                st.write("**🎯 Area Prioritas**")
                top_3_kabkots = df_filtered.groupby('nama_kabupaten_kota')['jumlah_kasus'].sum().nlargest(3)
                st.write("**Top 3 Kabupaten/Kota yang Memerlukan Perhatian:**")
                for i, (kabkot, kasus) in enumerate(top_3_kabkots.items(), 1):
                    st.write(f"{i}. {kabkot}: **{kasus:,.0f} kasus**")
            st.markdown("---")
            st.write("**💊 Rekomendasi Mitigasi Umum**")
            st.markdown("""
            1. **Fokus Intervensi**: Prioritaskan kabupaten/kota dengan kasus tertinggi untuk program fogging dan 3M Plus
            2. **Surveilans Ketat**: Tingkatkan monitoring di area dengan tren peningkatan signifikan
            3. **Edukasi Masyarakat**: Kampanye pencegahan DBD terutama menjelang musim hujan
            """)
        
        with tab4:
            st.header("💾 Export Data & Visualisasi")
            st.markdown("Download data dan visualisasi dalam berbagai format")
            col1, col2 = st.columns(2)
            with col1:
                st.subheader("📊 Export Data")
                csv_data = export_to_csv(df_filtered)
                st.download_button(
                    label="⬇️ Download Data Terfilter (CSV)", data=csv_data,
                    file_name=f"data_dbd_filtered_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv", use_container_width=True
                )
                summary_csv = export_to_csv(summary_df)
                st.download_button(
                    label="⬇️ Download Summary Data (CSV)", data=summary_csv,
                    file_name=f"summary_dbd_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv", use_container_width=True
                )
                top_kabkot_csv = export_to_csv(top_kabkots_table)
                st.download_button(
                    label="⬇️ Download Top Kab/Kota (CSV)", data=top_kabkot_csv,
                    file_name=f"top_kabkot_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv", use_container_width=True
                )
            with col2:
                st.subheader("📈 Export Visualisasi")
                st.info("💡 Klik tombol di bawah untuk generate dan download grafik dalam format PNG")
                try:
                    if st.button("📊 Generate Trend Chart PNG", use_container_width=True):
                        with st.spinner("Generating..."):
                            trend_fig_export = create_trend_chart(df_filtered)
                            img_bytes = export_figure_to_png(trend_fig_export)
                            st.download_button(
                                label="⬇️ Download Trend Chart", data=img_bytes,
                                file_name=f"trend_chart_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.png",
                                mime="image/png"
                            )
                    if st.button("🔥 Generate Heatmap PNG", use_container_width=True):
                        with st.spinner("Generating..."):
                            heatmap_fig_export = create_heatmap(df_filtered)
                            img_bytes = export_figure_to_png(heatmap_fig_export)
                            st.download_button(
                                label="⬇️ Download Heatmap", data=img_bytes,
                                file_name=f"heatmap_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.png",
                                mime="image/png"
                            )
                except Exception as e:
                    st.warning(f"Gagal generate PNG. Pastikan library 'kaleido' terinstall. (Error: {e})")
            
            if 'ai_insights' in st.session_state:
                st.markdown("---")
                st.subheader("🤖 Export AI Insights")
                insights_text = st.session_state['ai_insights']
                st.download_button(
                    label="⬇️ Download AI Insights (TXT)", data=insights_text,
                    file_name=f"ai_insights_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.txt",
                    mime="text/plain", use_container_width=True
                )
    else:
        st.markdown("""
        <div style='text-align: center; padding: 3rem; background: white; border-radius: 12px; box-shadow: 0 2px 8px rgba(0,0,0,0.08);'>
            <div style='font-size: 4rem;'>📭</div>
            <h2 style='color: #333; margin-bottom: 1rem;'>Tidak Ada Data</h2>
            <p style='color: #666; font-size: 1.1rem; margin-bottom: 2rem;'>
                Tidak ada data yang sesuai dengan filter yang dipilih
            </p>
            <p style='color: #667eea;'>💡 <strong>Saran:</strong> Coba ubah pilihan filter di sidebar.</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; padding: 2rem 0; color: #64748b;'>
        <p>Powered by <strong>Kelompok B6</strong></p>
        <p style='font-size: 0.875rem; margin-top: 0.5rem;'>Dashboard DBD Jawa Barat</p>
    </div>
    """, unsafe_allow_html=True)

def render_admin_panel():
    """
    Render seluruh halaman Admin Panel (dari admin.py).
    Logika "Simpan" dan "Hapus" telah diubah total untuk menggunakan API Backend.
    """
    
    with st.sidebar:
        st.markdown("""
        <div style='text-align: center; padding: 1.5rem 0; margin-bottom: 1.5rem; border-bottom: 1px solid rgba(255,255,255,0.2);'>
            <h2 style='color: white; margin: 0; font-size: 1.25rem; font-weight: 600;'>👨‍💼 Profil Admin</h2>
        </div>
        """, unsafe_allow_html=True)
        
        st.write(f"**Username:** {st.session_state.username}")
        st.write(f"**Role:** {st.session_state.role.capitalize()}")
        if st.session_state.role == "admin": # Diubah dari "daerah"
            st.write(f"**Wilayah:** {st.session_state.region_code}")
        
        st.markdown("<br>", unsafe_allow_html=True) 
        
        if st.button("Logout", use_container_width=True, type="secondary", key="admin_logout"):
            perform_logout()

    st.markdown('<h1 class="main-header">📊 Dashboard Admin Kasus DBD Jawa Barat</h1>', unsafe_allow_html=True)
    st.markdown('<p class="subtitle">Manajemen Data Kasus Demam Berdarah Dengue</p>', unsafe_allow_html=True)

    df_full = load_data() 
    
    if df_full is None:
        st.error("Gagal memuat data utama dari API. Panel Admin tidak dapat ditampilkan.")
        st.stop()
        
    if df_full.empty:
        st.warning("Data kosong. Silakan tambahkan data pertama.")
        df_display = create_empty_df()
    else:
        if st.session_state.role == "master_admin": # Diubah agar cocok dengan role backend
            st.header("Semua Data (Master Admin)")
            df_display = df_full.copy()
        else: # role == "admin"
            region_code = st.session_state.region_code
            nama_daerah_series = df_full[df_full['kode_kabupaten_kota'] == region_code]['nama_kabupaten_kota']
            nama_daerah = nama_daerah_series.iloc[0] if not nama_daerah_series.empty else f"Kode {region_code}"
            
            st.header(f"Data untuk Wilayah: {nama_daerah}")
            
            df_display = df_full[df_full['kode_kabupaten_kota'] == region_code].copy()
            
            if df_display.empty:
                st.warning("Belum ada data untuk wilayah Anda.")

    st.header("Kelola Data (CRUD)")

    if not df_display.empty:
        df_display.insert(0, "pilih_hapus", False)
    else:
        df_display["pilih_hapus"] = []

    config = {
        "pilih_hapus": st.column_config.CheckboxColumn(
            "Pilih Hapus", 
            help="Centang untuk menghapus baris. Klik 'Hapus Baris Terpilih' di bawah."
        ),
        "id": st.column_config.NumberColumn("ID", disabled=True) # ID tidak boleh diubah
    }

    if st.session_state.role == "admin": # Diubah dari "daerah"
        config.update({
            "kode_kabupaten_kota": st.column_config.TextColumn(disabled=True),
            "nama_kabupaten_kota": st.column_config.TextColumn(disabled=True),
            "kode_provinsi": st.column_config.TextColumn(disabled=True),
            "nama_provinsi": st.column_config.TextColumn(disabled=True),
            "satuan": st.column_config.TextColumn(disabled=True),
        })
    
    st.info("Untuk Edit/Tambah: Ubah langsung tabel di bawah dan klik 'Simpan Perubahan'.\n\nUntuk Hapus: Centang baris dan klik 'Hapus Baris Terpilih'.")
    
    edited_df = st.data_editor(
        df_display,
        num_rows="dynamic",
        column_config=config,
        key="data_editor",
        use_container_width=True,
        height=400 
    )

    col1, col2 = st.columns(2)

    with col1:
        if st.button("💾 Simpan Perubahan (Edit/Tambah)", use_container_width=True, type="primary"):
            token = st.session_state.token
            headers = {"Authorization": f"Bearer {token}"}
            
            changes = st.session_state.data_editor
            edited_rows = changes.get("edited_rows", {})
            added_rows = changes.get("added_rows", [])
            
            success_count = 0
            error_count = 0
            
            # --- 1. PROSES BARIS YANG DIEDIT (PATCH) ---
            with st.spinner("Memperbarui baris yang diedit..."):
                for row_index, edits in edited_rows.items():
                    try:
                        # Pastikan row_index ada di dataframe
                        if row_index < len(df_display):
                            row_id = df_display.iloc[row_index]['id']
                            payload = edits # Payload hanya berisi kolom yang berubah
                            
                            response = requests.patch(
                                f"{API_BASE_URL}/kasus_dbd/{row_id}", 
                                json=payload, 
                                headers=headers
                            )
                            
                            if response.status_code != 200:
                                error_count += 1
                                st.error(f"Gagal update baris (ID: {row_id}): {response.json().get('error', response.text)}")
                            else:
                                success_count += 1
                        else:
                            st.warning(f"Index baris {row_index} tidak ditemukan, dilewati.")
                    except Exception as e:
                        error_count += 1
                        st.error(f"Error update baris (Index: {row_index}): {e}")

            # --- 2. PROSES BARIS YANG DITAMBAH (POST) ---
            with st.spinner("Menambahkan baris baru..."):
                for new_row_data in added_rows:
                    try:
                        new_row_data.pop("pilih_hapus", None)
                        
                        if st.session_state.role == "admin":
                            region_code = st.session_state.region_code
                            
                            if not df_display.empty:
                                nama_daerah = df_display['nama_kabupaten_kota'].iloc[0]
                                nama_prov = df_display['nama_provinsi'].iloc[0]
                                kode_prov = df_display['kode_provinsi'].iloc[0]
                                satuan_default = df_display['satuan'].iloc[0]
                            else: # Data kosong, pakai default
                                nama_daerah = f"Wilayah {region_code}" # Perlu cara lebih baik
                                nama_prov = "JAWA BARAT"
                                kode_prov = 32
                                satuan_default = "ORANG"

                            new_row_data['kode_kabupaten_kota'] = region_code
                            new_row_data['nama_kabupaten_kota'] = nama_daerah
                            new_row_data['kode_provinsi'] = kode_prov
                            new_row_data['nama_provinsi'] = nama_prov
                            new_row_data['satuan'] = satuan_default
                        
                        response = requests.post(
                            f"{API_BASE_URL}/kasus_dbd", 
                            json=new_row_data, 
                            headers=headers
                        )
                        
                        if response.status_code != 201:
                            error_count += 1
                            st.error(f"Gagal menambah baris baru: {response.json().get('error', response.text)}")
                        else:
                            success_count += 1
                    except Exception as e:
                        error_count += 1
                        st.error(f"Error menambah baris baru: {e}")

            # --- 3. Tampilkan Hasil & Rerun ---
            if success_count > 0:
                st.success(f"{success_count} perubahan berhasil disimpan!")
            if error_count > 0:
                st.warning(f"{error_count} perubahan gagal. Cek pesan error di atas.")
            
            st.cache_data.clear() 
            st.rerun()

    with col2:
        if st.button("🗑️ Hapus Baris Terpilih", use_container_width=True):
            token = st.session_state.token
            headers = {"Authorization": f"Bearer {token}"}
            
            rows_to_delete = edited_df[edited_df["pilih_hapus"] == True]
            
            if rows_to_delete.empty:
                st.warning("Tidak ada baris yang dipilih untuk dihapus.")
            else:
                success_count = 0
                error_count = 0
                
                with st.spinner(f"Menghapus {len(rows_to_delete)} baris..."):
                    for index, row in rows_to_delete.iterrows():
                        try:
                            row_id = row['id']
                            response = requests.delete(
                                f"{API_BASE_URL}/kasus_dbd/{row_id}", 
                                headers=headers
                            )
                            
                            if response.status_code != 200:
                                error_count += 1
                                st.error(f"Gagal hapus baris (ID: {row_id}): {response.json().get('error', response.text)}")
                            else:
                                success_count += 1
                        except Exception as e:
                            error_count += 1
                            st.error(f"Error hapus baris (ID: {row_id}): {e}")
                
                if success_count > 0:
                    st.success(f"{success_count} baris berhasil dihapus!")
                if error_count > 0:
                    st.warning(f"{error_count} baris gagal dihapus.")
                
                st.cache_data.clear() 
                st.rerun()

    # --- TAMPILKAN LOG UNTUK MASTER ADMIN ---
    if st.session_state.role == "master_admin": # Diubah agar cocok dengan role backend
        st.markdown("---")
        st.header("📜 Log Aktivitas Admin")
        
        if st.button("🔄 Muat Ulang Log"):
            st.cache_data.clear()
            st.rerun()
            
        log_df = load_logs(st.session_state.token)
        
        if log_df.empty:
            st.info("Belum ada aktivitas yang tercatat.")
        else:
            data_actions = ["CREATE", "UPDATE", "DELETE"]
            auth_actions = ["LOGIN_SUCCESS", "LOGIN_FAIL"]
            access_actions = ["ACCESS_DENIED"]
            
            data_log_df = log_df[log_df['action_type'].isin(data_actions)].sort_values(by="log_time", ascending=False)
            auth_log_df = log_df[log_df['action_type'].isin(auth_actions)].sort_values(by="log_time", ascending=False)
            access_log_df = log_df[log_df['action_type'].isin(access_actions)].sort_values(by="log_time", ascending=False)
            
            st.subheader("1. Log Aktivitas Perubahan Data (CRUD)")
            if data_log_df.empty:
                st.info("Belum ada aktivitas perubahan data (tambah, edit, hapus) yang tercatat.")
            else:
                st.dataframe(
                    data_log_df, use_container_width=True, height=300,
                    column_config={"ip_address": None, "target_table": None, "status": None}
                )
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            st.subheader("2. Log Aktivitas Login & Gagal Akses")
            log_auth_access = pd.concat([auth_log_df, access_log_df]).sort_values(by="log_time", ascending=False)
            
            if log_auth_access.empty:
                st.info("Belum ada aktivitas login atau gagal akses yang tercatat.")
            else:
                st.dataframe(
                    log_auth_access, use_container_width=True, height=300,
                    column_config={"target_table": None, "record_identifier": None}
                )
    
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; padding: 2rem 0; color: #64748b;'>
        <p>Panel Admin Dashboard DBD</p>
        <p style='font-size: 0.875rem; margin-top: 0.5rem;'>© 2025</p>
    </div>
    """, unsafe_allow_html=True)


# --- MAIN APP ROUTER (LOGIKA UTAMA) ---

def main():
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False
        st.session_state.role = None
        st.session_state.username = None
        st.session_state.region_code = None
        st.session_state.token = None # Token JWT

    if not st.session_state.logged_in:
        
        st.markdown('<h1 class="main-header">🔒 Login Aplikasi Dashboard DBD</h1>', unsafe_allow_html=True)
        st.markdown('<p class="subtitle">Silakan login sebagai Admin atau masuk sebagai Guest</p>', unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([1, 1.5, 1])
        with col2:
            
            st.markdown("### 👨‍💼 Login Admin")
            with st.form("login_form"):
                username = st.text_input("Username")
                password = st.text_input("Password", type="password")
                login_button = st.form_submit_button(
                    "Login Admin", 
                    use_container_width=True, 
                    type="primary"
                )

                if login_button:
                    success, token, role, user_name, region_code = check_login(username, password)
                    if success:
                        st.session_state.logged_in = True
                        st.session_state.role = role
                        st.session_state.username = user_name
                        st.session_state.region_code = region_code
                        st.session_state.token = token # Simpan token di session
                        st.cache_data.clear() 
                        st.rerun()
                    else:
                        # Pesan error spesifik sudah ditampilkan oleh check_login()
                        if 'Koneksi' not in st.session_state: # Hindari pesan ganda
                             st.error("Username atau Password salah!")
            
            st.markdown(
                "<p style='text-align: center; margin: 1rem 0; color: #64748b;'>atau</p>", 
                unsafe_allow_html=True
            )
            
            if st.button("Masuk sebagai Guest", use_container_width=True, type="secondary"):
                st.session_state.logged_in = True
                st.session_state.role = "user" # Role "user" untuk routing ke dashboard
                st.session_state.username = "guest"
                st.session_state.region_code = None
                st.session_state.token = None # Guest tidak punya token
                
                st.cache_data.clear()
                st.rerun()

    else:
        if st.session_state.role == "user":
            render_dashboard()
        elif st.session_state.role in ["master_admin", "admin"]: # Diubah agar cocok dengan backend
            render_admin_panel()
        else:
            st.error("Peran pengguna tidak dikenali. Silakan logout dan login kembali.")
            if st.button("Logout"):
                perform_logout()

if __name__ == "__main__":
    # Pastikan file .env dimuat jika ada
    load_dotenv() 
    main()