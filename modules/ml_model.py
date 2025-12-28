import os
import numpy as np
import joblib
from tensorflow.keras.models import load_model

# Logları gizle
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

MODEL_DIR = "models"

# Performans için modelleri bellekte (RAM) tutalım (Cache)
# {bina_id: (model, scaler)}
MEMORY_CACHE = {}

def model_yukle(bina_id):
    """
    Modeli önce RAM'den (Cache) arar, yoksa diskten yükler.
    """
    if bina_id in MEMORY_CACHE:
        return MEMORY_CACHE[bina_id]

    model_path = os.path.join(MODEL_DIR, f"model_{bina_id}.keras")
    scaler_path = os.path.join(MODEL_DIR, f"scaler_{bina_id}.pkl")

    if not os.path.exists(model_path) or not os.path.exists(scaler_path):
        return None, None

    try:
        model = load_model(model_path)
        scaler = joblib.load(scaler_path)
        
        # RAM'e kaydet (Bir sonraki istekte disk okuması yapmasın)
        MEMORY_CACHE[bina_id] = (model, scaler)
        return model, scaler
    except Exception as e:
        print(f"Model yükleme hatası (ID: {bina_id}): {e}")
        return None, None

def anomali_kontrol(bina_id, gecmis_veri, yeni_deger):
    """
    Eğitilmiş modeli kullanarak anomali tespiti yapar.
    Saniyeler değil, milisaniyeler sürer.
    """
    model, scaler = model_yukle(bina_id)
    
    # Model yoksa (Yeni bina veya eğitilmemiş) varsayılan kontrol yap
    if model is None:
        # Basit istatistiksel kontrol (Fallback)
        avg = np.mean(gecmis_veri[-30:]) if len(gecmis_veri) > 0 else 0
        if yeni_deger > avg * 2.5: return "ANORMAL (Model Yok)"
        return "NORMAL (Model Yok)"

    # --- TAHMİN ---
    pencere = 7
    # Son 7 günü al
    son_veri = np.array(gecmis_veri[-pencere:]).reshape(-1, 1)
    
    # Scaler ile dönüştür
    son_veri_scaled = scaler.transform(son_veri)
    input_data = son_veri_scaled.reshape(1, pencere, 1)

    # Hızlı tahmin
    tahmin_scaled = model.predict(input_data, verbose=0)
    tahmin_raw = scaler.inverse_transform(tahmin_scaled)[0][0]

    # --- KARAR MEKANİZMASI ---
    # Standart sapma hesabı
    std_sapma = np.std(gecmis_veri[-30:]) if len(gecmis_veri) > 30 else 10
    fark = abs(yeni_deger - tahmin_raw)
    
    esik_deger = std_sapma * 2.5
    
    if fark > esik_deger:
        durum = "YÜKSEK" if yeni_deger > tahmin_raw else "DÜŞÜK"
        return "ANORMAL" # Frontend bu stringe göre kırmızı yakacak
        
    return "NORMAL"

def gelecek_tahmin_et(bina_id, gecmis_veri, gun_sayisi=10):
    """Eğitilmiş modelle gelecek tahmini yapar."""
    model, scaler = model_yukle(bina_id)
    if model is None: return []

    pencere = 7
    raw_data = np.array(gecmis_veri[-pencere:]).reshape(-1, 1)
    current_input = scaler.transform(raw_data).reshape(1, pencere, 1)
    
    tahminler = []

    for _ in range(gun_sayisi):
        pred = model.predict(current_input, verbose=0)
        tahminler.append(pred[0, 0])
        current_input = np.append(current_input[:, 1:, :], [pred], axis=1)

    sonuclar = scaler.inverse_transform(np.array(tahminler).reshape(-1, 1))
    return [float(f"{x[0]:.2f}") for x in sonuclar]