import streamlit as st
import pandas as pd
import time
import random

# --- SAYFA AYARLARI ---
st.set_page_config(page_title="Matematik Akıcılık Müdahale Programı", layout="wide")

# --- VERİ VE SABİTLER (Araştırma Metninden Alınan Veriler) ---
#
PROBLEMS_DB = {
    "basit": [
        (2,2), (2,3), (2,4), (2,5), (3,3), (3,4), (3,5), (4,4), (4,5), (5,5)
    ],
    "orta": [
        (2,6), (2,7), (2,8), (2,9), (3,6), (3,7), (3,8), (3,9),
        (4,6), (4,7), (4,8), (4,9), (5,6), (5,7), (5,8), (5,9)
    ],
    "zor": [
        (6,6), (6,7), (6,8), (6,9), (7,7), (7,8), (7,9), (8,8), (8,9), (9,9)
    ]
}

# Eğitim Aşaması için Toplama İşlemleri
TRAINING_DB = [
    (3,4), (2,6), (8,1), (5,3), (3,2), (9,3), (3,3), (4,6), (2,7), (8,4)
]

# --- YARDIMCI FONKSİYONLAR ---
def generate_problem_set(mode="müdahale", count=18):
    """
    Araştırmadaki zorluk seviyelerine göre dengeli soru seti oluşturur.
   
    """
    problems = []
    if mode == "eğitim":
        # Eğitimde Toplama İşlemi
        base_probs = TRAINING_DB * 2 
        selected = random.sample(base_probs, count)
        return [{"q": f"{a} + {b}", "a": a+b} for a, b in selected]
    
    else:
        # Müdahalede Çarpma İşlemi (Basit, Orta, Zor karışık)
        all_p = PROBLEMS_DB["basit"] + PROBLEMS_DB["orta"] + PROBLEMS_DB["zor"]
        selected = random.sample(all_p, count)
        # Değişme özelliğini rastgele uygula (2x9 veya 9x2)
        final_list = []
        for a, b in selected:
            if random.choice([True, False]):
                final_list.append({"q": f"{a} x {b}", "a": a*b})
            else:
                final_list.append({"q": f"{b} x {a}", "a": a*b})
        return final_list

# --- SESSION STATE BAŞLATMA ---
if 'page' not in st.session_state:
    st.session_state.page = "home"
if 'kkk_step' not in st.session_state:
    st.session_state.kkk_step = 0  # 0: Oku, 1: Kapat/Yaz, 2: Kontrol
if 'current_problem_index' not in st.session_state:
    st.session_state.current_problem_index = 0
if 'score' not in st.session_state:
    st.session_state.score = 0
if 'problems' not in st.session_state:
    st.session_state.problems = []

# --- MODÜLLER ---

def home_page():
    st.title("🎓 Matematik Akıcılık Müdahale Programı")
    st.markdown("""
    Bu uygulama, **Matematik Öğrenme Güçlüğü (Diskalkuli)** olan öğrenciler için kanıta dayalı stratejiler içerir.
    
    **Müdahale Protokolü:**
    1. **Başlangıç Düzeyi (Yoklama):** Çocuğun hızını ölçün.
    2. **Eğitim:** Stratejileri öğrenirken *Toplama İşlemi* modunu kullanın.
    3. **Uygulama:** Akıcılık kazanmak için *Çarpma İşlemi* modunu kullanın.
    """)
    
    col1, col2 = st.columns(2)
    with col1:
        st.info("**Mod Seçimi**")
        mode = st.radio("Çalışma Türü:", ["Eğitim (Toplama)", "Müdahale (Çarpma)"])
        st.session_state.mode = "eğitim" if "Eğitim" in mode else "müdahale"
    
    st.divider()
    st.subheader("Uygulamaya Başla")
    c1, c2, c3 = st.columns(3)
    if c1.button("📝 Yoklama (Probe) Başlat"):
        st.session_state.page = "probe"
        st.experimental_rerun()
    if c2.button("🙈 Kapat-Kopyala-Karşılaştır"):
        st.session_state.page = "kkk"
        st.session_state.problems = generate_problem_set(st.session_state.mode)
        st.session_state.current_problem_index = 0
        st.session_state.kkk_step = 0
        st.experimental_rerun()
    if c3.button("🎧 Dinleyerek İşlem Yapma"):
        st.session_state.page = "diy"
        st.session_state.problems = generate_problem_set(st.session_state.mode)
        st.session_state.current_problem_index = 0
        st.experimental_rerun()

def kkk_module():
    st.title("🙈 Kapat-Kopyala-Karşılaştır (KKK)")
    st.progress((st.session_state.current_problem_index / 18))
    
    if st.session_state.current_problem_index >= len(st.session_state.problems):
        st.success("🎉 Oturum Tamamlandı! Harikasın!")
        if st.button("Ana Sayfaya Dön"):
            st.session_state.page = "home"
            st.experimental_rerun()
        return

    problem = st.session_state.problems[st.session_state.current_problem_index]
    
    # 4 Sütunlu Yapı Simülasyonu
    col_model, col_fold, col_write, col_check = st.columns([2, 1, 2, 2])

    # ADIM 1: OKU VE İNCELE
    if st.session_state.kkk_step == 0:
        with col_model:
            st.info(f"**MODEL:**\n\n# {problem['q']} = {problem['a']}")
            st.caption("İşlemi sesli oku ve incele.")
        
        with col_fold:
            st.write("➡️")
            if st.button("KAPAT (Katla)"):
                st.session_state.kkk_step = 1
                st.experimental_rerun()

    # ADIM 2: KAPAT VE YAZ
    elif st.session_state.kkk_step == 1:
        with col_model:
            st.warning("🔒 (Kapalı)")
        
        with col_write:
            st.write("**SEN YAZ:**")
            user_input = st.number_input("Cevap:", key="kkk_input", step=1, label_visibility="collapsed")
            if st.button("AÇ VE KONTROL ET"):
                st.session_state.user_ans = user_input
                st.session_state.kkk_step = 2
                st.experimental_rerun()

    # ADIM 3: KARŞILAŞTIR
    elif st.session_state.kkk_step == 2:
        with col_model:
            st.info(f"**MODEL:**\n\n# {problem['q']} = {problem['a']}")
        
        with col_write:
            st.write(f"**SENİN CEVABIN:** {int(st.session_state.user_ans)}")
        
        with col_check:
            is_correct = int(st.session_state.user_ans) == problem['a']
            if is_correct:
                st.success("✅ DOĞRU!")
                st.balloons()
                if st.button("Sonraki Soru"):
                    st.session_state.current_problem_index += 1
                    st.session_state.kkk_step = 0
                    st.experimental_rerun()
            else:
                st.error("❌ YANLIŞ")
                st.write("Üzerini çiz ve baştan başla.")
                if st.button("Başa Dön (Düzeltme)"):
                    st.session_state.kkk_step = 0 # Hata düzeltme: En başa dön
                    st.experimental_rerun()

def diy_module():
    st.title("🎧 Dinleyerek İşlem Yapma (DİY)")
    
    delay_mode = st.radio("Bekleme Süresi:", [0, 4], horizontal=True)
    st.caption("Eğitim için 0 sn, Müdahale için 4 sn seçiniz.")
    
    if st.session_state.current_problem_index >= len(st.session_state.problems):
        st.success("🎉 Oturum Tamamlandı! Harikasın!")
        if st.button("Ana Sayfaya Dön"):
            st.session_state.page = "home"
            st.experimental_rerun()
        return

    problem = st.session_state.problems[st.session_state.current_problem_index]
    
    c1, c2 = st.columns([1, 2])
    
    with c1:
        st.metric(label="Soru", value=problem['q'])
    
    with c2:
        # Görsel/İşitsel Simülasyon
        placeholder = st.empty()
        input_placeholder = st.empty()
        
        if 'diy_timer_start' not in st.session_state:
            st.session_state.diy_timer_start = False

        if not st.session_state.diy_timer_start:
            if st.button("▶️ Ses Kaydını Başlat"):
                st.session_state.diy_timer_start = True
                st.experimental_rerun()
        
        else:
            # Bekleme Süresi Mantığı
            if delay_mode > 0:
                with placeholder.container():
                    st.warning(f"⏳ {delay_mode} saniye bekleme süresi...")
                    # Gerçek uygulamada burada ses dosyası çalınır
                    # Biz görsel progress bar ile simüle ediyoruz
                    my_bar = st.progress(0)
                    for percent_complete in range(100):
                        time.sleep(delay_mode / 100)
                        my_bar.progress(percent_complete + 1)
            
            # Süre dolunca veya 0 sn modunda cevabı göster (Sesli yanıt simülasyonu)
            placeholder.success(f"🔊 SES KAYDI: Cevap {problem['a']}")
            
            with input_placeholder.form(key=f"diy_form_{st.session_state.current_problem_index}"):
                ans = st.number_input("Cevabını Yaz:", step=1)
                submit = st.form_submit_button("Kontrol Et")
                
                if submit:
                    if ans == problem['a']:
                        st.toast("Bravo! Doğru.", icon="🎉")
                        st.session_state.current_problem_index += 1
                        st.session_state.diy_timer_start = False
                        time.sleep(1)
                        st.experimental_rerun()
                    else:
                        st.error("Yanlış. Duyduğun cevabı yaz.")

def probe_module():
    st.title("⏱️ 1 Dakikalık Yoklama (Probe)")
    
    if 'probe_started' not in st.session_state:
        st.session_state.probe_started = False
        st.session_state.start_time = 0
    
    if not st.session_state.probe_started:
        st.write("36 soruluk ızgara testi. Süre 1 dakika.")
        if st.button("Süreyi Başlat (3'ten geriye say)"):
            with st.spinner("3... 2... 1... Başla!"):
                time.sleep(3)
            st.session_state.probe_started = True
            st.session_state.start_time = time.time()
            # 36 Soru oluştur
            st.session_state.probe_problems = generate_problem_set("müdahale", 36)
            st.experimental_rerun()
    
    else:
        elapsed = time.time() - st.session_state.start_time
        remaining = 60 - elapsed
        
        if remaining <= 0:
            st.error("🛑 SÜRE BİTTİ! Kalemi Bırak.")
            st.session_state.probe_started = False
            # Burada puanlama mantığı eklenebilir
            if st.button("Yeni Test"):
                st.experimental_rerun()
        else:
            st.metric("Kalan Süre", f"{int(remaining)} sn")
            
            # Grid Yapısı Simülasyonu (6x6)
            with st.form("probe_form"):
                cols = st.columns(6)
                user_answers = []
                for i, p in enumerate(st.session_state.probe_problems):
                    with cols[i % 6]:
                        st.write(f"**{p['q']}**")
                        val = st.text_input("?", key=f"p_{i}", label_visibility="collapsed")
                        user_answers.append((p, val))
                
                if st.form_submit_button("Bitir"):
                    score = 0
                    for p, val in user_answers:
                        if val.isdigit() and int(val) == p['a']:
                            score += 1
                    st.success(f"Sonuç: {score} Doğru / 1 Dakika")
                    if score >= 15:
                        st.balloons()
                        st.write("🎉 Harika! Hedef ölçüte (15 doğru) ulaştın!")

# --- ANA AKIŞ ---
if st.session_state.page == "home":
    home_page()
elif st.session_state.page == "kkk":
    kkk_module()
elif st.session_state.page == "diy":
    diy_module()
elif st.session_state.page == "probe":
    probe_module()