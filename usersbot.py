import time
import requests
import random
import json

# --- AYARLAR ---
API_URL = "http://127.0.0.1:5000/api"
DOSYA_KONUM = 'city-location.json'

# Yapı Türlerine Göre Anlık Tüketim Aralıkları (Watt cinsinden, kWh'e çevrilecek)
CIHAZ_PROFILLERI = {
    "Apartman": {"min": 2, "max": 15},        # Örn: 2 kWh - 15 kWh (Tüm apartman toplamı)
    "Müstakil Ev": {"min": 1, "max": 8},
    "Fabrika": {"min": 100, "max": 400},      # Fabrikalar çok tüketir
    "Sanayi Bölgesi": {"min": 300, "max": 800},
    "Hastane": {"min": 50, "max": 150},
    "AVM (Alışveriş Merkezi)": {"min": 80, "max": 200},
    "Okul": {"min": 10, "max": 40},
    "Lise": {"min": 15, "max": 50},
    "Büyük Market": {"min": 20, "max": 60},
    "Varsayilan": {"min": 5, "max": 20}
}

def bina_verilerini_al():
    """Hangi binalar olduğunu öğrenmek için dosyayı okur"""
    try:
        with open(DOSYA_KONUM, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        print("Konum dosyası bulunamadı, API'den çekiliyor...")
        # Dosya yoksa API'den çekmeyi dener (Opsiyonel)
        return []

def simulasyon_baslat():
    print("--- 🤖 ENERJİ SİMÜLASYON BOTU BAŞLATILDI ---")
    print("Hedef: Tüm binalara rastgele sensör verisi göndermek.")
    print("Aksiyon: Her 15 saniyede bir güncelleme + %20 Anomali şansı.")
    print("Çıkış için CTRL+C yapın.\n")

    binalar = bina_verilerini_al()
    if not binalar:
        print("HATA: Bina listesi alınamadı.")
        return

    while True:
        print(f"\n[{time.strftime('%H:%M:%S')}] Yeni veri paketi gönderiliyor...")
        
        for bina in binalar:
            b_id = bina['id']
            b_tur = bina['type']
            
            # 1. Türüne göre normal tüketim aralığını bul
            profil = CIHAZ_PROFILLERI.get(b_tur, CIHAZ_PROFILLERI["Varsayilan"])
            normal_tuketim = random.randint(profil['min'], profil['max'])
            
            # 2. Anomali Simülasyonu (%20 Şans)
            # Sunumda aksiyon olsun diye bazen aşırı yüksek veya düşük değer üretiyoruz
            anomali_zar = random.random()
            final_deger = normal_tuketim
            
            if anomali_zar < 0.15: # %15 ihtimalle AŞIRI YÜKSEK (Kaçak/Arıza)
                final_deger = int(normal_tuketim * random.uniform(2.5, 4.0))
                print(f"   ⚠️ {b_tur} (ID:{b_id}) -> AŞIRI YÜKSEK TÜKETİM SİMÜLASYONU ({final_deger} kWh)")
            
            elif anomali_zar > 0.95: # %5 ihtimalle SIFIR/DÜŞÜK (Kesinti)
                final_deger = 0
                print(f"   🔻 {b_tur} (ID:{b_id}) -> KESİNTİ SİMÜLASYONU")

            # 3. API'ye Gönder
            payload = {
                "id": b_id,
                "value": final_deger
            }
            
            try:
                # Arka arkaya çok hızlı istek atıp sunucuyu kilitlememek için minik bekleme
                # time.sleep(0.05) 
                requests.post(f"{API_URL}/add-data", json=payload)
            except Exception as e:
                print(f"   ❌ Hata (ID:{b_id}): {e}")

        print("   ✅ Tüm binalar güncellendi. 15 saniye bekleniyor...")
        time.sleep(15)

if __name__ == "__main__":
    simulasyon_baslat()