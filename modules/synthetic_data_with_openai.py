import random

# Tüketim Profilleri
TUKETIM_PROFILLERI = {
    "Apartman": {"min": 7, "max": 14, "haftasonu_carpani": 1.1},
    "Müstakil Ev": {"min": 10, "max": 20, "haftasonu_carpani": 1.2},
    "Fabrika": {"min": 5000, "max": 8000, "haftasonu_carpani": 0.4},
    "Sanayi Bölgesi": {"min": 10000, "max": 15000, "haftasonu_carpani": 0.5},
    "Hastane": {"min": 2500, "max": 3500, "haftasonu_carpani": 1.0},
    "Lise": {"min": 200, "max": 400, "haftasonu_carpani": 0.05},
    "İlkokul": {"min": 150, "max": 300, "haftasonu_carpani": 0.05},
    "AVM (Alışveriş Merkezi)": {"min": 3000, "max": 5000, "haftasonu_carpani": 1.5},
    "Büyük Market": {"min": 400, "max": 700, "haftasonu_carpani": 1.3},
    "Polis Merkezi": {"min": 100, "max": 200, "haftasonu_carpani": 1.0},
    "İtfaiye": {"min": 80, "max": 150, "haftasonu_carpani": 1.0},
    "Belediye Binası": {"min": 800, "max": 1200, "haftasonu_carpani": 0.1},
    "Kütüphane": {"min": 50, "max": 100, "haftasonu_carpani": 0.8},
    "Cami": {"min": 20, "max": 50, "haftasonu_carpani": 1.2},
    "Şehir Parkı": {"min": 30, "max": 60, "haftasonu_carpani": 1.0}
}

def veri_uret(bina_turu, gun_sayisi=730):
    """Belirtilen tür için sentetik veri üretir."""
    profil = TUKETIM_PROFILLERI.get(bina_turu, {"min": 10, "max": 20, "haftasonu_carpani": 1.0})
    veriler = []
    
    for gun in range(gun_sayisi):
        base_tuketim = random.randint(profil["min"], profil["max"])
        haftanin_gunu = gun % 7
        yilin_gunu = gun % 365
        
        # Hafta sonu etkisi
        haftasonu_etkisi = profil["haftasonu_carpani"] if haftanin_gunu >= 5 else 1.0
            
        # Mevsimsellik
        mevsim_katsayisi = 1.0
        if yilin_gunu < 90 or yilin_gunu > 300: mevsim_katsayisi = 1.35 # Kış
        elif 150 < yilin_gunu < 260: mevsim_katsayisi = 1.45 # Yaz
        
        # Okul Tatili
        if ("Okul" in bina_turu or "Lise" in bina_turu) and (160 < yilin_gunu < 250):
            mevsim_katsayisi = 0.15 
        
        anlik_deger = base_tuketim * haftasonu_etkisi * mevsim_katsayisi
        noise = random.uniform(0.9, 1.1)
        final_deger = int(anlik_deger * noise)
        
        veriler.append(max(0, final_deger))
        
    return veriler