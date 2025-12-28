import sys
import os
current_dir = os.path.dirname(os.path.abspath(__file__)) # models klasörü
parent_dir = os.path.dirname(current_dir) # Ana proje klasörü
sys.path.append(parent_dir)
import numpy as np
import joblib # Scaler'ları kaydetmek için
from sklearn.preprocessing import MinMaxScaler
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Input
import modules.sturucture_data_provider as provider

# TensorFlow loglarını gizle
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

MODEL_DIR = "models"

def modelleri_egit_ve_kaydet():
    print("--- 🧠 ML MODELLERİ EĞİTİLİYOR (BU BİRAZ SÜREBİLİR) ---")
    
    # Klasör yoksa oluştur
    if not os.path.exists(MODEL_DIR):
        os.makedirs(MODEL_DIR)

    sehir_verisi = provider.verileri_yukle()
    toplam_bina = len(sehir_verisi)
    
    for index, bina in enumerate(sehir_verisi):
        bina_id = bina['id']
        veriler = bina['gunluk_tuketimler']
        
        # En az 60 günlük veri lazım
        if len(veriler) < 60:
            print(f"⚠️ Bina {bina_id}: Yetersiz veri, atlanıyor.")
            continue

        print(f"[{index+1}/{toplam_bina}] Bina {bina_id} eğitiliyor...", end="\r")

        # --- VERİ HAZIRLAMA ---
        raw_data = np.array(veriler).reshape(-1, 1)
        scaler = MinMaxScaler(feature_range=(0, 1))
        scaled_data = scaler.fit_transform(raw_data)

        pencere = 7
        X, y = [], []
        for i in range(len(scaled_data) - pencere):
            X.append(scaled_data[i:(i+pencere), 0])
            y.append(scaled_data[i+pencere, 0])
        
        X, y = np.array(X), np.array(y)
        X = np.reshape(X, (X.shape[0], X.shape[1], 1))

        # --- MODEL MİMARİSİ ---
        model = Sequential()
        model.add(Input(shape=(pencere, 1)))
        model.add(LSTM(50))
        model.add(Dense(1))
        model.compile(optimizer='adam', loss='mse')

        # Eğit (Epoch sayısını artırdık çünkü bir kere yapacağız)
        model.fit(X, y, epochs=20, batch_size=16, verbose=0)

        # --- KAYDETME ---
        # 1. Modeli kaydet (.keras formatı yeni standarttır)
        model_path = os.path.join(MODEL_DIR, f"model_{bina_id}.keras")
        model.save(model_path)
        
        # 2. Scaler'ı kaydet (Veriyi eski haline döndürmek için şart)
        scaler_path = os.path.join(MODEL_DIR, f"scaler_{bina_id}.pkl")
        joblib.dump(scaler, scaler_path)

    print(f"\n✅ Tüm modeller başarıyla '{MODEL_DIR}' klasörüne kaydedildi.")

if __name__ == "__main__":
    modelleri_egit_ve_kaydet()