import streamlit as st
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl
import matplotlib.pyplot as plt
import pandas as pd

# --- 1. SAYFA YAPILANDIRMASI ---
st.set_page_config(page_title="Akıllı Şehir Bulanık Mantık", layout="wide", page_icon="🏙️")

# Sidebar - Proje Bilgileri
st.sidebar.title("📌 Proje Künyesi")
st.sidebar.info("""
**Öğrenci:** Ayşe  
**Bölüm:** Bilişim Sistemleri ve Teknolojileri  
**Ders:** Bulanık Mantık  
""")
st.sidebar.divider()
st.sidebar.write("Bu sistem, trafik ve enerji optimizasyonu için geliştirilmiştir.")

# --- 2. PROBLEM TANIMI VE SENARYO ---
st.title("🏙️ Akıllı Şehir: Trafik ve Enerji Yönetim Sistemi")
with st.expander("📝 Proje Senaryosu ve Amacı", expanded=True):
    st.write("""
    **Problem:** Sabit süreli trafik ışıkları ve sürekli maksimum güçte yanan sokak lambaları enerji israfına ve zaman kaybına neden olur.
    
    **Çözüm:** Giriş verilerine (Yoğunluk, Işık, Görüş) göre Bulanık Mantık (Fuzzy Logic) kullanarak yeşil ışık sürelerini ve lamba parlaklığını anlık olarak optimize eden sistem.
    """)

# --- 3. BULANIK MANTIK TASARIMI (MATEMATİKSEL ARKA PLAN) ---

# Aralıkların Tanımlanması
x_yogunluk = np.arange(0, 101, 1)
x_isik = np.arange(0, 1001, 1)
x_gorus = np.arange(0, 11, 1)
x_isik_suresi = np.arange(10, 91, 1)
x_parlaklik = np.arange(0, 101, 1)

# Üyelik Fonksiyonları (Grafik çizimi için manuel tanımlama)
isik_kisa = fuzz.trimf(x_isik_suresi, [10, 10, 40])
isik_orta = fuzz.trimf(x_isik_suresi, [30, 50, 70])
isik_uzun = fuzz.trimf(x_isik_suresi, [60, 90, 90])

parlak_dusuk = fuzz.trimf(x_parlaklik, [0, 0, 40])
parlak_orta = fuzz.trimf(x_parlaklik, [30, 50, 70])
parlak_yuksek = fuzz.trimf(x_parlaklik, [60, 100, 100])

# Kontrol Sistemi Tanımları
yogunluk = ctrl.Antecedent(x_yogunluk, 'yogunluk')
gun_isigi = ctrl.Antecedent(x_isik, 'gun_isigi')
gorus = ctrl.Antecedent(x_gorus, 'gorus')
res_isik = ctrl.Consequent(x_isik_suresi, 'res_isik')
res_parlak = ctrl.Consequent(x_parlaklik, 'res_parlak')

# Otomatik Üyelik Atamaları
yogunluk.automf(3, names=['az', 'normal', 'cok'])
gun_isigi.automf(3, names=['karanlik', 'alacakaranlik', 'aydinlik'])
gorus.automf(3, names=['kotu', 'orta', 'iyi'])

res_isik['kisa'] = isik_kisa
res_isik['orta'] = isik_orta
res_isik['uzun'] = isik_uzun

res_parlak['dusuk'] = parlak_dusuk
res_parlak['orta'] = parlak_orta
res_parlak['yuksek'] = parlak_yuksek

# Kural Tabanı (15 Kural)
rules = [
    ctrl.Rule(yogunluk['cok'] & gorus['iyi'], res_isik['uzun']),
    ctrl.Rule(yogunluk['az'] & gorus['iyi'], res_isik['kisa']),
    ctrl.Rule(gun_isigi['karanlik'], res_parlak['yuksek']),
    ctrl.Rule(gun_isigi['aydinlik'], res_parlak['dusuk']),
    ctrl.Rule(gorus['kotu'], (res_isik['orta'], res_parlak['yuksek'])),
    ctrl.Rule(yogunluk['cok'] & gun_isigi['karanlik'], (res_isik['uzun'], res_parlak['yuksek'])),
    ctrl.Rule(yogunluk['az'] & gun_isigi['aydinlik'], (res_isik['kisa'], res_parlak['dusuk'])),
    ctrl.Rule(yogunluk['normal'], res_isik['orta']),
    ctrl.Rule(yogunluk['cok'] & gorus['kotu'], res_isik['uzun']),
    ctrl.Rule(yogunluk['az'] & gorus['kotu'], res_isik['orta']),
    ctrl.Rule(gun_isigi['alacakaranlik'], res_parlak['orta']),
    ctrl.Rule(yogunluk['cok'] & gun_isigi['alacakaranlik'], res_isik['uzun']),
    ctrl.Rule(gun_isigi['karanlik'] & gorus['iyi'], res_parlak['orta']),
    ctrl.Rule(yogunluk['az'] & gorus['orta'], res_isik['kisa']),
    ctrl.Rule(gorus['orta'], (res_isik['orta'], res_parlak['orta']))
]

system = ctrl.ControlSystem(rules)
sim = ctrl.ControlSystemSimulation(system)

# --- 4. KURAL TABLOSU ---
with st.expander("📜 Karar Mekanizması (Kural Tablosu)"):
    df_rules = pd.DataFrame({
        "No": range(1, 16),
        "EĞER (Girişler)": [
            "Yoğunluk Çok & Görüş İyi", "Yoğunluk Az & Görüş İyi", "Karanlık Hava", "Aydınlık Hava",
            "Görüş Kötü", "Yoğunluk Çok & Karanlık", "Yoğunluk Az & Aydınlık", "Normal Trafik",
            "Yoğunluk Çok & Görüş Kötü", "Yoğunluk Az & Görüş Kötü", "Alacakaranlık", "Yoğunluk Çok & Alacakaranlık",
            "Karanlık & İyi Görüş", "Yoğunluk Az & Orta Görüş", "Orta Görüş Genel"
        ],
        "O HALDE (Sonuçlar)": [
            "Işık Uzun", "Işık Kısa", "Parlaklık Yüksek", "Parlaklık Düşük", "Işık Orta & Parlaklık Yüksek",
            "Işık Uzun & Parlaklık Yüksek", "Işık Kısa & Parlaklık Düşük", "Işık Orta", "Işık Uzun",
            "Işık Orta", "Parlaklık Orta", "Işık Uzun", "Parlaklık Orta", "Işık Kısa", "Işık Orta & Parlaklık Orta"
        ]
    })
    st.table(df_rules)

# --- 5. GİRİŞ VE HESAPLAMA ---
st.header("🎮 Giriş Parametrelerini Ayarlayın")
col_in1, col_in2, col_in3 = st.columns(3)
v_yogunluk = col_in1.slider("Araç Yoğunluğu (%)", 0, 100, 50)
v_isik = col_in2.slider("Gün Işığı (Lümen)", 0, 1000, 300)
v_gorus = col_in3.slider("Görüş Mesafesi (KM)", 0, 10, 8)

if st.button("🚀 SİSTEMİ ÇALIŞTIR VE ANALİZ ET"):
    try:
        sim.input['yogunluk'] = v_yogunluk
        sim.input['gun_isigi'] = v_isik
        sim.input['gorus'] = v_gorus
        sim.compute()

        # Sonuçlar
        out_isik = sim.output['res_isik']
        out_parlak = sim.output['res_parlak']

        st.divider()
        st.subheader("🎯 Hesaplanan Optimizasyon Sonuçları")
        r_col1, r_col2 = st.columns(2)
        r_col1.metric("Önerilen Yeşil Işık Süresi", f"{out_isik:.2f} Saniye")
        r_col2.metric("Önerilen Lamba Parlaklığı", f"% {out_parlak:.2f}")

        # --- 6. MANUEL GRAFİK ÇİZİMİ (GARANTİ ÇÖZÜM) ---
        st.subheader("📈 Karar Analiz Grafikleri (Durulaştırma Kanıtı)")
        
        # Işık Süresi Çizimi
        fig1, ax1 = plt.subplots(figsize=(10, 4))
        ax1.plot(x_isik_suresi, isik_kisa, 'b', label='Kısa')
        ax1.plot(x_isik_suresi, isik_orta, 'g', label='Orta')
        ax1.plot(x_isik_suresi, isik_uzun, 'r', label='Uzun')
        # Hesaplanan alanın altını boyuyoruz (Grafiğin dolması için)
        ax1.fill_between(x_isik_suresi, 0, fuzz.interp_membership(x_isik_suresi, isik_orta, out_isik), color='Orange', alpha=0.5)
        ax1.axvline(x=out_isik, color='black', linestyle='--', linewidth=2, label='Sonuç')
        ax1.set_title("Yeşil Işık Süresi Karar Alanı")
        ax1.legend()
        st.pyplot(fig1)

        # Parlaklık Çizimi
        fig2, ax2 = plt.subplots(figsize=(10, 4))
        ax2.plot(x_parlaklik, parlak_dusuk, 'b', label='Düşük')
        ax2.plot(x_parlaklik, parlak_orta, 'g', label='Orta')
        ax2.plot(x_parlaklik, parlak_yuksek, 'r', label='Yüksek')
        # Hesaplanan alanın altını boyuyoruz (Grafiğin dolması için)
        ax2.fill_between(x_parlaklik, 0, fuzz.interp_membership(x_parlaklik, parlak_orta, out_parlak), color='Blue', alpha=0.5)
        ax2.axvline(x=out_parlak, color='black', linestyle='--', linewidth=2, label='Sonuç')
        ax2.set_title("Lamba Parlaklığı Karar Alanı")
        ax2.legend()
        st.pyplot(fig2)

        st.success("Analiz tamamlandı. Grafikteki dolgulu alanlar bulanık çıkarım sonucudur.")

    except Exception as e:
        st.error(f"Sistem bir hata verdi. Lütfen girişleri değiştirin. Hata: {e}")

st.divider()
st.caption("© 2026 - Ayşe / Mersin Üniversitesi / Bulanık Mantık Ödevi")