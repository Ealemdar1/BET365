import streamlit as st
import pandas as pd
import numpy as np
import os

st.set_page_config(page_title="Gelişmiş Oran Analiz Sistemi", layout="wide")

st.title("📊 ORAN KUTBU (Sadeleştirilmiş Analiz Paneli)")
st.markdown("---")

# --- ÖNBELLEK TEMİZLEME BUTONU (SOL MENÜ) ---
if st.sidebar.button("♻️ Önbelleği (Cache) Temizle", use_container_width=True):
    st.cache_data.clear()
    st.sidebar.success("Önbellek başarıyla temizlendi!")

BAHISCILER = {
    "Pinnacle": {
        "acilis":  {"H": "PSH",    "D": "PSD",    "A": "PSA"},
        "kapanis": {
            "H": "PSCH",
            "D": "PSCD",
            "A": "PSCA",
        },
    },
    "Bet365": {
        "acilis":  {"H": "B365H",  "D": "B365D",  "A": "B365A"},
        "kapanis": {
            "H": "B365CH",
            "D": "B365CD",
            "A": "B365CA",
        },
    },
    "Bwin": {
        "acilis":  {"H": "BWH",    "D": "BWD",    "A": "BWA"},
        "kapanis": {
            "H": "BWCH",
            "D": "BWCD",
            "A": "BWCA",
        },
    },
    "Interwetten": {
        "acilis":  {"H": "IWH",    "D": "IWD",    "A": "IWA"},
        "kapanis": {
            "H": "IWCH",
            "D": "IWCD",
            "A": "IWCA",
        },
    },
    "William Hill": {
        "acilis":  {"H": "WHH",    "D": "WHD",    "A": "WHA"},
        "kapanis": {
            "H": "WHCH",
            "D": "WHCD",
            "A": "WHCA",
        },
    },
    "VC Bet": {
        "acilis":  {"H": "VCH",    "D": "VCD",    "A": "VCA"},
        "kapanis": {
            "H": "VCCH",
            "D": "VCCD",
            "A": "VCCA",
        },
    },
    "Betvictor": {
        "acilis":  {"H": "BVH",    "D": "BVD",    "A": "BVA"},
        "kapanis": {
            "H": "BVCH",
            "D": "BVCD",
            "A": "BVCA",
        },
    },
    "Ortalama (Betbrain)": {
        "acilis":  {"H": "BbAvH",  "D": "BbAvD",  "A": "BbAvA"},
        "kapanis": {
            "H": "BbAvCH",
            "D": "BbAvCD",
            "A": "BbAvCA",
        },
    },
    "Maksimum (Betbrain)": {
        "acilis":  {"H": "BbMxH",  "D": "BbMxD",  "A": "BbMxA"},
        "kapanis": {
            "H": "BbMxCH",
            "D": "BbMxCD",
            "A": "BbMxCA",
        },
    },
}

MODE_ACILIS = "Sadece Açılış"
MODE_KAPANIS = "Sadece Kapanış"
MODE_VEYA = "Her İkisi (VEYA - biri yeterli)"
MODE_VE = "Her İkisi (VE - ikisi de uyumlu)"

uploaded_files = [
    "all-euro-data-2010-2011.xlsx", "all-euro-data-2011-2012.xlsx",
    "all-euro-data-2012-2013.xlsx", "all-euro-data-2013-2014.xlsx",
    "all-euro-data-2014-2015.xlsx", "all-euro-data-2015-2016.xlsx",
    "all-euro-data-2016-2017.xlsx", "all-euro-data-2017-2018.xlsx",
    "all-euro-data-2018-2019.xlsx", "all-euro-data-2019-2020.xlsx",
    "all-euro-data-2020-2021.xlsx", "all-euro-data-2021-2022.xlsx",
    "all-euro-data-2022-2023.xlsx", "all-euro-data-2023-2024.xlsx",
    "all-euro-data-2024-2025.xlsx", "all-euro-data-2025-2026.xlsx",
    "all-euro-data-2026-2027.xlsx"
]

lig_aciklamalari = {
    "D1": "D1 (Almanya Bundesliga)", "D2": "D2 (Almanya Bundesliga 2)",
    "E0": "E0 (İngiltere Premier Lig)", "E1": "E1 (İngiltere Championship)",
    "E2": "E2 (İngiltere League One)", "E3": "E3 (İngiltere League Two)",
    "SP1": "SP1 (İspanya La Liga)", "SP2": "SP2 (İspanya Segunda Division)",
    "I1": "I1 (İtalya Serie A)", "I2": "I2 (İtalya Serie B)",
    "F1": "F1 (Fransa Ligue 1)", "F2": "F2 (Fransa Ligue 2)",
    "N1": "N1 (Hollanda Eredivisie)", "B1": "B1 (Belçika Pro League)",
    "P1": "P1 (Portekiz Liga NOS)", "T1": "T1 (Türkiye Süper Ligi)",
    "SC0": "SC0 (İskoçya Premiership)", "SC1": "SC1 (İskoçya Championship)",
    "SC2": "SC2 (İskoçya League One)", "SC3": "SC3 (İskoçya League Two)",
    "G1": "G1 (Yunanistan Super League)", "EC": "EC (Avrupa Kupaları)",
    "CL": "CL (Şampiyonlar Ligi)",
    "ARG": "ARG (Arjantin Liga Profesional)", "AUT": "AUT (Avusturya Bundesliga)",
    "BRA": "BRA (Brezilya Serie A)", "CHN": "CHN (Çin Süper Ligi)",
    "DNK": "DNK (Danimarka Superliga)", "FIN": "FIN (Finlandiya Veikkausliiga)",
    "IRL": "IRL (İrlanda Premier Division)", "JPN": "JPN (Japonya J1 League)",
    "MEX": "MEX (Meksika Liga MX)", "NOR": "NOR (Norveç Eliteserien)",
    "POL": "POL (Polonya Ekstraklasa)", "ROU": "ROU (Romanya Liga I)",
    "RUS": "RUS (Rusya Premier Lig)", "SWE": "SWE (İsveç Allsvenskan)",
    "SWZ": "SWZ (İsviçre Süper Lig)", "USA": "USA (Amerika MLS)"
}

def taraf_belirle(skor_str):
    try:
        ev, dep = map(int, skor_str.split('-'))
        if ev > dep:
            return '1'
        elif ev < dep:
            return '2'
        else:
            return 'X'
    except:
        return '?'

@st.cache_data
def verileri_yukle_ve_birlestir(files):
    tum_veriler = []
    lig_aciklamalari_clean = {k.strip().upper(): v for k, v in lig_aciklamalari.items()}

    for file in files:
        if os.path.exists(file):
            xls = pd.ExcelFile(file)
            for sheet_name in xls.sheet_names:
                df_sheet = pd.read_excel(file, sheet_name=sheet_name)
                if not df_sheet.empty:
                    df_sheet['Source_File'] = file
                    temiz_kod = str(sheet_name).strip().upper()
                    aciklama = lig_aciklamalari_clean.get(temiz_kod, str(sheet_name).strip())
                    df_sheet['Source_Sheet'] = aciklama
                    
                    # --- Kolon Standardizasyonu ---
                    if 'Home' in df_sheet.columns and 'HomeTeam' not in df_sheet.columns:
                        df_sheet['HomeTeam'] = df_sheet['Home']
                    if 'Away' in df_sheet.columns and 'AwayTeam' not in df_sheet.columns:
                        df_sheet['AwayTeam'] = df_sheet['Away']
                    
                    if 'HG' in df_sheet.columns and 'FTHG' not in df_sheet.columns:
                        df_sheet['FTHG'] = df_sheet['HG']
                    if 'AG' in df_sheet.columns and 'FTAG' not in df_sheet.columns:
                        df_sheet['FTAG'] = df_sheet['AG']
                    
                    if 'HTHG' not in df_sheet.columns:
                        df_sheet['HTHG'] = np.nan
                    if 'HTAG' not in df_sheet.columns:
                        df_sheet['HTAG'] = np.nan
                        
                    tum_veriler.append(df_sheet)
    if tum_veriler:
        return pd.concat(tum_veriler, ignore_index=True, sort=False)
    return pd.DataFrame()

if uploaded_files:
    df_all_leagues = verileri_yukle_ve_birlestir(uploaded_files)
    if not df_all_leagues.empty:
        st.success(f"✅ {len(df_all_leagues)} arşiv kaydı birleştirildi!")
    else:
        st.warning("Sistemde okunacak arşiv dosyaları bulunamadı ya da dosyalar boş.")
        st.stop()
else:
    st.stop()

col_opt1, col_opt2 = st.columns(2)
with col_opt1:
    mod = st.radio("Analiz Modu", options=["Tek Bahisçi", "Herhangi Biri (Tüm Bahisçiler)"], horizontal=True)
with col_opt2:
    oran_tipi = st.radio("Oran Tipi", options=[MODE_ACILIS, MODE_KAPANIS, MODE_VEYA, MODE_VE], horizontal=True)

acilis_kullan = oran_tipi in [MODE_ACILIS, MODE_VEYA, MODE_VE]
kapanis_kullan = oran_tipi in [MODE_KAPANIS, MODE_VEYA, MODE_VE]

def bahisci_uygun_mu(isim, oran_tipi):
    sut = BAHISCILER[isim]
    ac_cols = list(sut["acilis"].values())
    kc_cols = list(sut["kapanis"].values())
    ac_exists = all(c in df_all_leagues.columns for c in ac_cols)
    kc_exists = all(c in df_all_leagues.columns for c in kc_cols)
    ac_ok = ac_exists and df_all_leagues[ac_cols].notna().any().any()
    kc_ok = kc_exists and df_all_leagues[kc_cols].notna().any().any()
    if oran_tipi == MODE_ACILIS: return ac_ok
    elif oran_tipi == MODE_KAPANIS: return kc_ok
    elif oran_tipi == MODE_VEYA: return ac_ok or kc_ok
    elif oran_tipi == MODE_VE: return ac_ok and kc_ok
    return False

mevcut_bahisciler = [isim for isim in BAHISCILER if bahisci_uygun_mu(isim, oran_tipi)]
if not mevcut_bahisciler:
    st.error("Seçilen kriterlere uygun veri seti bulunamadı.")
    st.stop()

if mod == "Tek Bahisçi":
    secilen_bahisci = st.selectbox("Bahisçi Seç", options=mevcut_bahisciler)
    aranacak_bahisciler = [secilen_bahisci]
else:
    aranacak_bahisciler = st.multiselect("Taranacak Bahisçiler", options=mevcut_bahisciler, default=mevcut_bahisciler)
    if not aranacak_bahisciler:
        aranacak_bahisciler = mevcut_bahisciler

ps_h = ps_d = ps_a = None
ps_h_k = ps_d_k = ps_a_k = None

if acilis_kullan:
    st.markdown("### 📈 Açılış Oranları")
    col1, col2, col3 = st.columns(3)
    with col1: ps_h = st.number_input("Ev (Açılış)", min_value=1.0, max_value=20.0, value=2.60, step=0.01)
    with col2: ps_d = st.number_input("Beraberlik (Açılış)", min_value=1.0, max_value=20.0, value=3.75, step=0.01)
    with col3: ps_a = st.number_input("Deplasman (Açılış)", min_value=1.0, max_value=20.0, value=2.37, step=0.01)

if kapanis_kullan:
    st.markdown("### 📉 Kapanış Oranları")
    col1, col2, col3 = st.columns(3)
    with col1: ps_h_k = st.number_input("Ev (Kapanış)", min_value=1.0, max_value=20.0, value=2.60, step=0.01)
    with col2: ps_d_k = st.number_input("Beraberlik (Kapanış)", min_value=1.0, max_value=20.0, value=3.75, step=0.01)
    with col3: ps_a_k = st.number_input("Deplasman (Kapanış)", min_value=1.0, max_value=20.0, value=2.37, step=0.01)

tolerans = st.slider("Oran Toleransı (±)", min_value=0.0, max_value=0.30, value=0.05, step=0.01)
mac_limiti = st.select_slider("Maksimum Maç Sınırı", options=[10, 20, 50, 100, 200, 500, 1000], value=100)

benzersiz_ligler = sorted(df_all_leagues['Source_Sheet'].dropna().unique().tolist())
secilen_ligler = st.sidebar.multiselect("Lig Filtrele", benzersiz_ligler)

if st.button("⚡ Analizi Başlat", use_container_width=True):
    df_temp = df_all_leagues.copy()
    if secilen_ligler:
        df_temp = df_temp[df_temp['Source_Sheet'].isin(secilen_ligler)]

    eslesen_satirlar = []
    for bahisci in aranacak_bahisciler:
        if bahisci not in BAHISCILER: continue
        sut = BAHISCILER[bahisci]
        ac_cols, kc_cols = sut["acilis"], sut["kapanis"]

        tmp = df_temp.copy()
        mask_ac = mask_kc = None

        if acilis_kullan:
            ac_h, ac_d, ac_a = ac_cols["H"], ac_cols["D"], ac_cols["A"]
            if all(c in tmp.columns for c in [ac_h, ac_d, ac_a]):
                for c in [ac_h, ac_d, ac_a]: tmp[c] = pd.to_numeric(tmp[c], errors='coerce')
                mask_ac = (tmp[ac_h].between(ps_h - tolerans, ps_h + tolerans) &
                           tmp[ac_d].between(ps_d - tolerans, ps_d + tolerans) &
                           tmp[ac_a].between(ps_a - tolerans, ps_a + tolerans))

        if kapanis_kullan:
            kc_h, kc_d, kc_a = kc_cols["H"], kc_cols["D"], kc_cols["A"]
            if all(c in tmp.columns for c in [kc_h, kc_d, kc_a]):
                for c in [kc_h, kc_d, kc_a]: tmp[c] = pd.to_numeric(tmp[c], errors='coerce')
                mask_kc = (tmp[kc_h].between(ps_h_k - tolerans, ps_h_k + tolerans) &
                           tmp[kc_d].between(ps_d_k - tolerans, ps_d_k + tolerans) &
                           tmp[kc_a].between(ps_a_k - tolerans, ps_a_k + tolerans))

        if oran_tipi == MODE_ACILIS: final_mask = mask_ac
        elif oran_tipi == MODE_KAPANIS: final_mask = mask_kc
        elif oran_tipi == MODE_VEYA:
            final_mask = (mask_ac | mask_kc) if (mask_ac is not None and mask_kc is not None) else (mask_ac if mask_ac is not None else mask_kc)
        elif oran_tipi == MODE_VE:
            final_mask = (mask_ac & mask_kc) if (mask_ac is not None and mask_kc is not None) else None
        else: final_mask = None

        if final_mask is None: continue
        matched = tmp[final_mask].copy()
        if not matched.empty:
            matched['Eslesen_Bahisci'] = bahisci
            eslesen_satirlar.append(matched)

    if not eslesen_satirlar:
        st.warning("Eşleşen hiçbir maç bulunamadı.")
    else:
        birlesik = pd.concat(eslesen_satirlar, ignore_index=True)
        grup_kolonlari = [c for c in ['Date', 'HomeTeam', 'AwayTeam', 'Source_Sheet'] if c in birlesik.columns]

        if grup_kolonlari:
            agg_dict = {'Eslesen_Bahisci': lambda x: ', '.join(sorted(set(x)))}
            for c in ['HTHG', 'HTAG', 'FTHG', 'FTAG']:
                if c in birlesik.columns:
                    agg_dict[c] = 'first'
            final_tablo = birlesik.groupby(grup_kolonlari, as_index=False).agg(agg_dict)
        else:
            final_tablo = birlesik.copy()

        for col in ['HTHG', 'HTAG', 'FTHG', 'FTAG']:
            if col in final_tablo.columns:
                final_tablo[col] = pd.to_numeric(final_tablo[col], errors='coerce').fillna(0).astype(int)
            else:
                final_tablo[col] = 0

        final_tablo['İY'] = final_tablo['HTHG'].astype(str) + '-' + final_tablo['HTAG'].astype(str)
        final_tablo['MS'] = final_tablo['FTHG'].astype(str) + '-' + final_tablo['FTAG'].astype(str)

        if len(final_tablo) > mac_limiti:
            final_tablo = final_tablo.head(mac_limiti)

        st.subheader(f"🎯 {len(final_tablo)} Maç Gösteriliyor")
        st.dataframe(final_tablo, use_container_width=True)

        st.markdown("### 📊 Skor ve İstatistiki Dağılımlar")
        col_stat1, col_stat2, col_stat3 = st.columns(3)

        iy_dagilim = final_tablo['İY'].value_counts().reset_index()
        iy_dagilim.columns = ['İY Skoru', 'Adet']

        ms_dagilim = final_tablo['MS'].value_counts().reset_index()
        ms_dagilim.columns = ['MS Skoru', 'Adet']

        temp_copy = final_tablo.copy()
        temp_copy['İY/MS'] = temp_copy['İY'].apply(taraf_belirle) + '/' + temp_copy['MS'].apply(taraf_belirle)
        iyms_dagilim = temp_copy['İY/MS'].value_counts().reset_index()
        iyms_dagilim.columns = ['İY/MS', 'Adet']

        with col_stat1:
            st.markdown("⚽ **İY Skor Dağılımı**")
            st.dataframe(iy_dagilim, use_container_width=True)
        with col_stat2:
            st.markdown("🏆 **MS Skor Dağılımı**")
            st.dataframe(ms_dagilim, use_container_width=True)
        with col_stat3:
            st.markdown("📈 **İY/MS Kombinasyonu (Taraf)**")
            st.dataframe(iyms_dagilim, use_container_width=True)

import requests

import requests
import time
import re
from difflib import SequenceMatcher
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

# --- Flashscore canlı bülten + tam oran eşleşmesi (Excel arşivi) ---
FS_FEED = "https://www.flashscore.com/x/feed/"
FS_HDR = {"User-Agent": "Mozilla/5.0", "x-fsign": "SW9D1eZo", "Referer": "https://www.flashscore.com/"}
FS_ODDS = "https://global.ds.lsapp.eu/odds/pq_graphql"
# Flashscore bookmakerId eşlemesi (HDA full-time)
FS_BOOKMAKERS = {
    "Bet365": [16],
    "Pinnacle": [18, 160, 14],
    "William Hill": [15],
    "Bwin": [60],
    "Interwetten": [21],
    "Ortalama (Betbrain)": [14, 15, 16, 21, 26, 60, 76, 429, 841, 895],
}
EXCEL_TO_FS_LEAGUE = {
    "E0": "İngiltere Premier Lig", "E1": "İngiltere Championship", "E2": "İngiltere League One", "E3": "İngiltere League Two",
    "EC": "İngiltere National League", "SC0": "İskoçya Premiership", "SC1": "İskoçya Championship",
    "SC2": "İskoçya League One", "SC3": "İskoçya League Two",
    "D1": "Almanya Bundesliga", "D2": "Almanya Bundesliga 2", "SP1": "İspanya La Liga", "SP2": "İspanya Segunda Division",
    "I1": "İtalya Serie A", "I2": "İtalya Serie B", "F1": "Fransa Ligue 1", "F2": "Fransa Ligue 2",
    "B1": "Belçika Pro League", "N1": "Hollanda Eredivisie", "P1": "Portekiz Liga NOS",
    "T1": "Türkiye Süper Ligi", "G1": "Yunanistan Super League",
}
TARGET_SHEETS = set(EXCEL_TO_FS_LEAGUE.keys())
# Flashscore lig sayfası yolları (Excel sheet -> Flashscore path)
SHEET_TO_FS_PATH = {
    "E0": "england/premier-league", "E1": "england/championship", "E2": "england/league-one", "E3": "england/league-two",
    "EC": "england/national-league", "SC0": "scotland/premiership", "SC1": "scotland/championship",
    "SC2": "scotland/league-one", "SC3": "scotland/league-two",
    "D1": "germany/bundesliga", "D2": "germany/2-bundesliga", "SP1": "spain/laliga", "SP2": "spain/laliga2",
    "I1": "italy/serie-a", "I2": "italy/serie-b", "F1": "france/ligue-1", "F2": "france/ligue-2",
    "B1": "belgium/jupiler-pro-league", "N1": "netherlands/eredivisie", "P1": "portugal/liga-portugal",
    "T1": "turkey/super-lig", "G1": "greece/super-league",
}
# Flashscore lig başlığı (ZA) -> panel lig adı
FS_ZA_TO_TR = {
    "ENGLAND: PREMIER LEAGUE": "İngiltere Premier Lig",
    "ENGLAND: CHAMPIONSHIP": "İngiltere Championship",
    "ENGLAND: LEAGUE ONE": "İngiltere League One",
    "ENGLAND: LEAGUE TWO": "İngiltere League Two",
    "ENGLAND: NATIONAL LEAGUE": "İngiltere National League",
    "SCOTLAND: PREMIERSHIP": "İskoçya Premiership",
    "SCOTLAND: CHAMPIONSHIP": "İskoçya Championship",
    "SCOTLAND: LEAGUE ONE": "İskoçya League One",
    "SCOTLAND: LEAGUE TWO": "İskoçya League Two",
    "GERMANY: BUNDESLIGA": "Almanya Bundesliga",
    "GERMANY: 2. BUNDESLIGA": "Almanya Bundesliga 2",
    "SPAIN: LALIGA": "İspanya La Liga",
    "SPAIN: LALIGA2": "İspanya Segunda Division",
    "ITALY: SERIE A": "İtalya Serie A",
    "ITALY: SERIE B": "İtalya Serie B",
    "FRANCE: LIGUE 1": "Fransa Ligue 1",
    "FRANCE: LIGUE 2": "Fransa Ligue 2",
    "BELGIUM: JUPILER PRO LEAGUE": "Belçika Pro League",
    "NETHERLANDS: EREDIVISIE": "Hollanda Eredivisie",
    "PORTUGAL: LIGA PORTUGAL": "Portekiz Liga NOS",
    "TURKEY: SUPER LIG": "Türkiye Süper Ligi",
    "GREECE: SUPER LEAGUE": "Yunanistan Super League",
}
_FS_SEP = chr(172)   # ¬
_FS_KV = chr(247)    # ÷

def _map_fs_league(name):
    key = str(name or "").strip().upper()
    return FS_ZA_TO_TR.get(key, str(name or ""))

def _norm_name(s):
    s = str(s or "").lower()
    tr = str.maketrans("çğıöşüİı", "cgiosuii")
    s = s.translate(tr)
    for bad in ["fc ", " fc", "sc ", "afc ", "cf ", " ac", "ss ", "ssc ", "bk ", "sk ", " fk", " a.s.", " as"]:
        s = s.replace(bad, " ")
    return " ".join("".join(ch for ch in s if ch.isalnum() or ch.isspace()).split())

def _team_sim(a, b):
    a, b = _norm_name(a), _norm_name(b)
    if not a or not b:
        return 0.0
    return SequenceMatcher(None, a, b).ratio()

def _parse_fs_feed_text(text):
    recs = []
    for rec in text.split("~"):
        f = {}
        for kv in rec.split(_FS_SEP):
            if _FS_KV in kv:
                k, v = kv.split(_FS_KV, 1)
                f.setdefault(k, v)
        if f.get("AA") or f.get("ZA"):
            recs.append(f)
    return recs

def _collect_upcoming_from_text(text, now, end, league_default=""):
    out = []
    league = league_default
    for f in _parse_fs_feed_text(text):
        if "ZA" in f:
            league = f.get("ZA") or league
        if f.get("AA") and f.get("AB") == "1" and f.get("AD"):
            try:
                ts = int(f["AD"])
            except Exception:
                continue
            if now - 900 < ts < end:
                lg = league_default or _map_fs_league(league)
                out.append({
                    "id": f["AA"], "ts": ts, "league": lg,
                    "home": f.get("AE", ""), "away": f.get("AF", ""),
                    "ja": f.get("JA"), "jb": f.get("JB"),
                })
    return out

@st.cache_data(ttl=600, show_spinner=False)
def fetch_flashscore_upcoming(days_ahead=2, scope="target"):
    out = []
    now = time.time()
    end = now + days_ahead * 86400
    sess = requests.Session()
    # 1) Global gün feed'i (eski davranış: tüm lig/kupa maçları buradan gelir)
    for day in range(0, days_ahead + 1):
        try:
            r = sess.get(FS_FEED + f"f_1_{day}_3_en_1", headers=FS_HDR, timeout=20)
            if r.status_code == 200:
                out.extend(_collect_upcoming_from_text(r.text, now, end))
        except Exception:
            continue
    # 2) Hedef liglerin fixtures sayfaları (global feed'de kaçan maçlar için)
    if scope == "target":
        for code, path in SHEET_TO_FS_PATH.items():
            try:
                rr = sess.get(f"https://www.flashscore.com/football/{path}/fixtures/",
                              headers={"User-Agent": "Mozilla/5.0"}, timeout=20)
                if rr.status_code != 200:
                    continue
                blocks = re.findall(r'data:\s*`(.*?)`', rr.text, re.S)
                for block in blocks:
                    if ("AA" + _FS_KV) not in block:
                        continue
                    out.extend(_collect_upcoming_from_text(block, now, end, EXCEL_TO_FS_LEAGUE.get(code, "")))
            except Exception:
                continue
    seen = set(); uniq = []
    for m in out:
        if not m.get("id") or m["id"] in seen:
            continue
        seen.add(m["id"]); uniq.append(m)
    return uniq

FS_BOOK_NAMES = {16: "Bet365", 15: "William Hill", 60: "Bwin", 21: "Interwetten"}
_FS_BOOK_PRIORITY = [16, 15, 60, 21, 14, 26, 76, 429, 841, 895]

def _fs_hda_odds(event_id, ja, jb, book_ids):
    """book_ids=None ise ilk mevcut bahisçiyi döndürür: (h, d, a, bookmakerId)."""
    try:
        r = requests.get(FS_ODDS, headers={"User-Agent": "Mozilla/5.0"}, params={
            "_hash": "oce", "eventId": event_id, "projectId": 2,
            "geoIpCode": "GB", "geoIpSubdivisionCode": "GB34"}, timeout=20)
        js = r.json()
        blocks = js["data"]["findOddsByEventId"]["odds"]
    except Exception:
        return None
    cand_blocks = [b for b in blocks
                   if b.get("bettingType") == "HOME_DRAW_AWAY"
                   and b.get("bettingScope") == "FULL_TIME"
                   and (book_ids is None or b.get("bookmakerId") in book_ids)]
    if book_ids is None:
        cand_blocks.sort(key=lambda b: (_FS_BOOK_PRIORITY.index(b.get("bookmakerId"))
                                        if b.get("bookmakerId") in _FS_BOOK_PRIORITY else 99))
    for b in cand_blocks:
        h = d = a = None
        for it in b.get("odds", []):
            v = it.get("value")
            try:
                v = float(v)
            except Exception:
                continue
            pid = it.get("eventParticipantId")
            if pid == ja:
                h = v
            elif pid == jb:
                a = v
            elif pid is None:
                d = v
        if h and d and a:
            return (h, d, a, b.get("bookmakerId"))
    return None

@st.cache_data(ttl=600, show_spinner=False)
def fetch_flashscore_bulten(days_ahead, bahisci, scope="target"):
    book_ids = None if bahisci == "Tümü" else set(FS_BOOKMAKERS.get(bahisci, FS_BOOKMAKERS["Bet365"]))
    matches = fetch_flashscore_upcoming(days_ahead, scope)
    def worker(m):
        odds = _fs_hda_odds(m["id"], m.get("ja"), m.get("jb"), book_ids)
        if not odds:
            return None
        h, d, a, bid = odds
        dt = datetime.fromtimestamp(m["ts"], timezone(timedelta(hours=3)))
        return {
            "Tarih": dt.strftime("%d.%m.%Y %H:%M"),
            "TS": m["ts"],
            "Lig": m.get("league") or "?",
            "Ev": m.get("home", ""), "Dep": m.get("away", ""),
            "Maç": f"{m.get('home', '')} - {m.get('away', '')}",
            "1": h, "X": d, "2": a,
            "Bahisçi": FS_BOOK_NAMES.get(bid, f"FS #{bid}"),
        }
    with ThreadPoolExecutor(10) as ex:
        rows = [x for x in ex.map(worker, matches) if x]
    return pd.DataFrame(rows)

@st.cache_data(show_spinner=False)
def load_archive_for_bookmaker(files, bahisci):
    """Tümü seçilirse tüm bahisçilerin kapanış oranlarını uzun formatta (H/D/A + Bahisci) döndürür."""
    all_books = (bahisci == "Tümü")
    if all_books:
        book_cols = [(name, info["kapanis"]) for name, info in BAHISCILER.items()]
    else:
        info = BAHISCILER.get(bahisci, BAHISCILER["Bet365"])
        kc = info["kapanis"]
        book_cols = [(bahisci, kc)]
        colH, colD, colA = kc["H"], kc["D"], kc["A"]
    frames = []
    for file in files:
        if not os.path.exists(file):
            continue
        try:
            xls = pd.ExcelFile(file)
        except Exception:
            continue
        for sheet in xls.sheet_names:
            code = str(sheet).strip().upper()
            if code not in TARGET_SHEETS:
                continue
            try:
                df = pd.read_excel(file, sheet_name=sheet)
            except Exception:
                continue
            if df.empty:
                continue
            if "Home" in df.columns and "HomeTeam" not in df.columns:
                df["HomeTeam"] = df["Home"]
            if "Away" in df.columns and "AwayTeam" not in df.columns:
                df["AwayTeam"] = df["Away"]
            if "HG" in df.columns and "FTHG" not in df.columns:
                df["FTHG"] = df["HG"]
            if "AG" in df.columns and "FTAG" not in df.columns:
                df["FTAG"] = df["AG"]
            for c in ["HomeTeam", "AwayTeam", "FTHG", "FTAG"]:
                if c not in df.columns:
                    df[c] = np.nan
            for c in ["FTHG", "FTAG"]:
                df[c] = pd.to_numeric(df[c], errors="coerce")
            for bname, kc in book_cols:
                ch, cd, ca = kc["H"], kc["D"], kc["A"]
                if not all(c in df.columns for c in [ch, cd, ca]):
                    continue
                sub = pd.DataFrame({
                    "HomeTeam": df["HomeTeam"], "AwayTeam": df["AwayTeam"],
                    "H": pd.to_numeric(df[ch], errors="coerce"),
                    "D": pd.to_numeric(df[cd], errors="coerce"),
                    "A": pd.to_numeric(df[ca], errors="coerce"),
                    "FTHG": df["FTHG"], "FTAG": df["FTAG"],
                })
                sub["Bahisci"] = bname
                sub["LigKodu"] = code
                sub["Lig"] = EXCEL_TO_FS_LEAGUE.get(code, code)
                sub = sub.dropna(subset=["H", "D", "A", "FTHG", "FTAG"])
                frames.append(sub)
    if not frames:
        return pd.DataFrame(columns=["HomeTeam", "AwayTeam", "H", "D", "A", "FTHG", "FTAG", "LigKodu", "Lig", "Bahisci", "Sonuc"])
    all_df = pd.concat(frames, ignore_index=True)
    def _outcome(r):
        hg, ag = int(r["FTHG"]), int(r["FTAG"])
        if hg > ag:
            return "MS 1"
        if hg == ag:
            return "MS X"
        return "MS 2"
    all_df["Sonuc"] = all_df.apply(_outcome, axis=1)
    all_df["Skor"] = all_df["FTHG"].astype(int).astype(str) + "-" + all_df["FTAG"].astype(int).astype(str)
    return all_df

def _fmt_stats(counts, total):
    if total <= 0:
        return "-"
    top_k = max(counts, key=counts.get)
    top_v = counts[top_k]
    pct = 100 * top_v / total
    return f"{top_v}/{total} (%{pct:.0f}) {top_k}"

def _dist_stats(counts):
    return " ".join(f"{k}:{counts[k]}" for k in ["MS 1", "MS X", "MS 2"] if k in counts)

def _find_for_one(bulten_df, archive_df, bahisci, tol=0.0, kind="Tam", league_near_tol=0.08, scope="target"):
    colH, colD, colA = "H", "D", "A"
    arch = archive_df.copy()
    for c in [colH, colD, colA]:
        arch[c] = pd.to_numeric(arch[c], errors="coerce").round(2)
    rows = []
    for _, m in bulten_df.iterrows():
        oh, od, oa = round(float(m["1"]), 2), round(float(m["X"]), 2), round(float(m["2"]), 2)
        if tol <= 0:
            cand = arch[(arch[colH] == oh) & (arch[colD] == od) & (arch[colA] == oa)]
        else:
            cand = arch[(arch[colH].between(oh - tol, oh + tol)) &
                        (arch[colD].between(od - tol, od + tol)) &
                        (arch[colA].between(oa - tol, oa + tol))]
        if cand.empty:
            continue
        lig = m.get("Lig") or ""
        if lig not in EXCEL_TO_FS_LEAGUE.values():
            # eski davranış: yakın takım adlarına göre eşleşen satırın ligini tahmin et
            cand2 = cand.copy()
            cand2["_sim"] = cand2.apply(
                lambda r: max(_team_sim(m["Ev"], r["HomeTeam"]) + _team_sim(m["Dep"], r["AwayTeam"]),
                              _team_sim(m["Ev"], r["AwayTeam"]) + _team_sim(m["Dep"], r["HomeTeam"])), axis=1)
            lig = cand2.sort_values("_sim", ascending=False).iloc[0]["Lig"]
        lig_cand = cand[cand["Lig"] == lig]
        lg_total = len(lig_cand)
        lg_counts = lig_cand["Sonuc"].value_counts().to_dict()
        lg_rows = lig_cand
        lg_suffix = ""
        if lg_total == 0 and league_near_tol > 0:
            lig_pool = arch[arch["Lig"] == lig]
            lig_near = lig_pool[(lig_pool[colH].between(oh - league_near_tol, oh + league_near_tol)) &
                                (lig_pool[colD].between(od - league_near_tol, od + league_near_tol)) &
                                (lig_pool[colA].between(oa - league_near_tol, oa + league_near_tol))]
            if not lig_near.empty:
                lg_total = len(lig_near)
                lg_counts = lig_near["Sonuc"].value_counts().to_dict()
                lg_rows = lig_near
                lg_suffix = " (yakın)"
        if not lg_rows.empty and "Skor" in lg_rows.columns:
            skor_counts = lg_rows["Skor"].value_counts()
            top_skor = skor_counts.index[0]
            top_skor_str = f"{top_skor} ({int(skor_counts.iloc[0])}x)"
        else:
            top_skor_str = "-"
        g_counts = cand["Sonuc"].value_counts().to_dict()
        max_diff = round(max(float((cand[colH] - oh).abs().max()),
                             float((cand[colD] - od).abs().max()),
                             float((cand[colA] - oa).abs().max())), 2)
        row = {
            "Maç Tarihi": m["Tarih"],
            "Lig": lig,
            "Maç": m["Maç"],
            f"Oran ({bahisci})": f"{oh:.2f} - {od:.2f} - {oa:.2f}",
            "Eşleşme": kind,
            "Fark": max_diff,
            "Genel Başarı (Tüm Ligler)": _fmt_stats(g_counts, len(cand)),
            "Genel Dağılım": _dist_stats(g_counts),
            "Lig İçi Başarı": (_fmt_stats(lg_counts, lg_total) + lg_suffix) if lg_total > 0 else "-",
            "Lig İçi Dağılım": _dist_stats(lg_counts),
            "Lig İçi En Sık Skor": top_skor_str,
            "Eşleşme Sayısı (Global)": len(cand),
        }
        if bahisci == "Tümü":
            row["Flashscore Bahisçi"] = m.get("Bahisçi", "")
            row["Arşiv Bahisçi"] = ", ".join(sorted(set(cand["Bahisci"].dropna().tolist()))) if "Bahisci" in cand.columns else ""
        rows.append(row)
    return rows

def find_exact_matches(bulten_df, archive_df, bahisci, tol=0.0, near_tol=0.08, scope="target"):
    if bulten_df is None or bulten_df.empty or archive_df is None or archive_df.empty:
        return pd.DataFrame()
    rows = _find_for_one(bulten_df, archive_df, bahisci, tol=tol, kind="Tam", scope=scope)
    if tol <= 0 and near_tol > 0:
        exact_ids = {(r["Maç Tarihi"], r["Maç"]) for r in rows}
        rest = bulten_df[~bulten_df.apply(lambda r: (r["Tarih"], r["Maç"]) in exact_ids, axis=1)]
        if not rest.empty:
            rows += _find_for_one(rest, archive_df, bahisci, tol=near_tol, kind="Yakın", scope=scope)
    df = pd.DataFrame(rows)
    if not df.empty:
        df = df.sort_values(["Eşleşme", "Eşleşme Sayısı (Global)", "Maç Tarihi"],
                            ascending=[True, False, True]).drop(columns=["Eşleşme Sayısı (Global)"])
    return df

st.markdown("---")
st.header("⚡ Flashscore Güncel Bülten & Tam Eşleşen Oranlar (Gerçek)")
st.info("Flashscore'dan seçilen bahisçinin güncel bülten oranlarını çeker, 2010-2027 Excel arşivinde **aynı bahisçinin birebir aynı (1/X/2) kapanış oranına** sahip maçları bulur. Sonuçlar hem TÜM LİGLER (global) hem de maçın kendi ligi için ayrı gösterilir.")

col_a, col_b = st.columns([2, 1])
with col_a:
    secilen_bahisci_fs = st.selectbox(
        "Hedef Bahisçi (Flashscore + Excel arşivi)",
        ["Tümü", "Bet365", "Pinnacle", "William Hill", "Bwin", "Interwetten", "Ortalama (Betbrain)"],
        index=0,
        key="fs_bahisci"
    )
with col_b:
    gun_sec = st.selectbox("Bülten aralığı", ["Bugün + Yarın (48 saat)", "Bugün (24 saat)", "3 gün"], index=0)
    days_ahead = 2 if "48" in gun_sec else (1 if "24" in gun_sec else 3)

kapsam = st.radio(
    "Tarama Kapsamı",
    ["22 Hedef Lig (Excel arşivindeki ligler)", "Global (Lig farketmeksizin tüm maçlar)"],
    index=0, horizontal=True, key="fs_kapsam"
)
scope = "global" if "Global" in kapsam else "target"
if secilen_bahisci_fs == "Tümü":
    st.caption("Tümü modu: Flashscore'da o maç için oranı bulunan ilk bahisçi kullanılır (Bet365 yoksa diğerleri); arşivde **tüm bahisçilerin** kapanış oranları taranır. Hangi bahisçi olduğu tabloda yazılır.")
if scope == "global":
    st.caption("Global mod: Flashscore'daki tüm lig/kupa maçları taranır; oran eşleşmesi Excel arşivindeki geçmiş oranlarla yapılır. Arşiv lig listesinde olmayan maçlarda lig, eşleşen satıra göre tahmin edilir (eski davranış).")

tolerans_fs = st.slider("Oran toleransı (tam eşleşme için 0 bırak)", 0.0, 0.10, 0.0, 0.01, key="fs_tol")
near_tol_fs = st.slider("Tam eşleşme yoksa yakın eşleşme toleransı", 0.0, 0.25, 0.12, 0.01, key="fs_near_tol")

if st.button("🚀 Flashscore Bültenini Tara ve Eşleşenleri Bul", type="primary"):
    with st.spinner(f"{secilen_bahisci_fs} için Flashscore bülteni çekiliyor..."):
        bulten_df = fetch_flashscore_bulten(days_ahead, secilen_bahisci_fs, scope)
    if bulten_df.empty:
        st.warning(f"Flashscore'ta {secilen_bahisci_fs} için oranı bulunan yaklaşan maç bulunamadı (seçilen aralık). Farklı bahisçi/aralık deneyin.")
    else:
        st.success(f"{len(bulten_df)} maç çekildi (Flashscore, {secilen_bahisci_fs}). Arşiv taranıyor...")
        with st.spinner("Excel arşivi taranıyor ve birebir oranlar eşleştiriliyor..."):
            archive_df = load_archive_for_bookmaker(uploaded_files, secilen_bahisci_fs)
            eslesen_df = find_exact_matches(bulten_df, archive_df, secilen_bahisci_fs,
                                            tol=tolerans_fs, near_tol=near_tol_fs, scope=scope)
        st.markdown("### 📊 Lig Bazlı Özet (tam eşleşen maç sayısı)")
        tam_df = eslesen_df[eslesen_df["Eşleşme"] == "Tam"] if not eslesen_df.empty else pd.DataFrame()
        lig_ozet = tam_df["Lig"].value_counts().reset_index() if not tam_df.empty else pd.DataFrame(columns=["Lig", "Adet"])
        lig_ozet.columns = ["Lig", "Tam Eşleşen Maç"]
        tum_ligler = pd.DataFrame({"Lig": list(EXCEL_TO_FS_LEAGUE.values())})
        if scope == "global":
            tum_ligler = pd.concat([tum_ligler, lig_ozet[["Lig"]]], ignore_index=True).drop_duplicates()
        lig_ozet = tum_ligler.merge(lig_ozet, on="Lig", how="left").fillna(0)
        lig_ozet["Tam Eşleşen Maç"] = lig_ozet["Tam Eşleşen Maç"].astype(int)
        lig_ozet = lig_ozet.sort_values(["Tam Eşleşen Maç", "Lig"], ascending=[False, True])
        top = lig_ozet[lig_ozet["Tam Eşleşen Maç"] > 0].head(4)
        if not top.empty:
            cols = st.columns(len(top))
            for i, (_, rr) in enumerate(top.iterrows()):
                cols[i].metric(rr["Lig"], f"{int(rr['Tam Eşleşen Maç'])} Maç", "Tam Eşleşen")
        else:
            st.info("Bu bültende seçilen bahisçi için birebir oran eşleşmesi bulunan lig yok (yakın eşleşmeler aşağıda listelenir).")
        with st.expander("Tüm liglerin özeti"):
            st.dataframe(lig_ozet, use_container_width=True, hide_index=True)

        st.markdown(f"### 📋 Tam / Yakın Eşleşen Maçlar ({secilen_bahisci_fs})")
        if eslesen_df.empty:
            st.warning("Bültendeki hiçbir maçın 1/X/2 oranı arşivde eşleşmedi. Aşağıda çekilen tüm bülten maçlarını görebilirsiniz.")
        else:
            st.dataframe(eslesen_df, use_container_width=True, hide_index=True)

        with st.expander("Çekilen tüm bülten maçları (Flashscore'dan canlı)"):
            st.dataframe(bulten_df.drop(columns=["TS"], errors="ignore"), use_container_width=True, hide_index=True)
