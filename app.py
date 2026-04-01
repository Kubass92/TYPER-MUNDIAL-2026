import streamlit as st
import pandas as pd
import requests

# --- KONFIGURACJA ---
# Wklej tutaj link CSV ze swojego opublikowanego Arkusza Google:
SHEET_CSV_URL = "TWÓJ_LINK_DO_OPUBLIKOWANEGO_ARKUSZA_CSV" 
API_KEY = '2b5e744d084a4b278786968038753754'
API_URL = "https://api.football-data.org/v4/competitions/WC/matches"

# --- SIDEBAR: LEGENDA ---
st.sidebar.title("📖 ZASADY PUNKTACJI")
st.sidebar.info("""
- **5 pkt** – **SUPER TRAFIENIE**: Wynik 100% zgodny.
- **2 pkt** – **AWANS**: Trafienie kto przejdzie dalej.
- **1 pkt** – **ZWYCIĘZCA**: Trafienie tylko rozstrzygnięcia.
""")

# --- FUNKCJE ---
def pobierz_dane_z_telefonu(url):
    try:
        df = pd.read_csv(url)
        return df
    except:
        return None

def pobierz_wyniki_api():
    headers = {'X-Auth-Token': API_KEY}
    try:
        r = requests.get(API_URL, headers=headers)
        return r.json().get('matches', [])
    except:
        return []

# --- GŁÓWNA LOGIKA ---
st.title("⚽ TYPER MUNDIAL 2026 - LIVE")
st.write("Edytuj typy w Arkuszu Google na telefonie, a potem odśwież tę stronę!")

if st.button('🔄 PRZELICZ PUNKTY'):
    typy = pobierz_dane_z_telefonu(SHEET_CSV_URL)
    mecze_live = pobierz_wyniki_api()

    if typy is not None and mecze_live:
        wyniki_map = {}
        for m in mecze_live:
            if m['status'] in ['FINISHED', 'IN_PLAY']:
                key = f"{m['homeTeam']['name']}-{m['awayTeam']['name']}"
                wyniki_map[key] = {
                    "score": (m['score']['fullTime']['home'], m['score']['fullTime']['away']),
                    "winner": m['homeTeam']['name'] if m['score']['winner'] == 'HOME_TEAM' else m['awayTeam']['name']
                }

        # Obliczanie rankingu
        tabela_punktowa = {}
        
        for index, row in typy.iterrows():
            gracz = row['Gracz']
            mecz_id = row['Mecz']
            typ_wynik = (row['Typ_Gospodarz'], row['Typ_Gosc'])
            typ_awans = row['Kto_Awans']

            if mecz_id in wyniki_map:
                real = wyniki_map[mecz_id]
                pkt = 0
                
                # 1. Super Trafienie
                if typ_wynik == real['score']:
                    pkt += 5
                # 2. Zwycięzca
                elif (typ_wynik[0] - typ_wynik[1]) * (real['score'][0] - real['score'][1]) > 0:
                    pkt += 1
                # 3. Awans
                if str(typ_awans).strip() == str(real['winner']).strip():
                    pkt += 2
                
                tabela_punktowa[gracz] = tabela_punktowa.get(gracz, 0) + pkt

        # Wyświetlanie
        res_df = pd.DataFrame(list(tabela_punktowa.items()), columns=['Uczestnik', 'Suma Punktów'])
        st.table(res_df.sort_values(by='Suma Punktów', ascending=False))
        
        st.success("Dane pobrane prosto z Twojego telefonu!")
    else:
        st.error("Błąd pobierania danych. Sprawdź link do arkusza lub API.")