import json
import os
from datetime import datetime
from modules.synthetic_data_with_openai import veri_uret

FILE_LOCATION = 'city-location.json'
FILE_CONSUMPTION = 'city-energy-consumption.json'
FILE_LOG = 'blackout_log.json'

def verileri_yukle():
    """Tüm veriyi yükler, yoksa oluşturur."""
    if not os.path.exists(FILE_CONSUMPTION):
        print("Veri dosyası bulunamadı, oluşturuluyor...")
        _ilk_kurulum()
        
    with open(FILE_CONSUMPTION, 'r', encoding='utf-8') as f:
        return json.load(f)

def verileri_kaydet(veriler):
    with open(FILE_CONSUMPTION, 'w', encoding='utf-8') as f:
        json.dump(veriler, f, ensure_ascii=False, indent=2)

def log_kesinti(bina_id, bina_tur, rota):
    kayit = {
        "zaman": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "bina_id": bina_id,
        "tur": bina_tur,
        "rota": str(rota),
        "sebep": "Yonetici Mudahalesi"
    }
    
    mevcut = []
    if os.path.exists(FILE_LOG):
        with open(FILE_LOG, 'r', encoding='utf-8') as f:
            mevcut = json.load(f)
    
    mevcut.append(kayit)
    with open(FILE_LOG, 'w', encoding='utf-8') as f:
        json.dump(mevcut, f, ensure_ascii=False, indent=2)

def _ilk_kurulum():
    if not os.path.exists(FILE_LOCATION):
        print(f"HATA: {FILE_LOCATION} bulunamadı!")
        return
        
    with open(FILE_LOCATION, 'r', encoding='utf-8') as f:
        locs = json.load(f)
        
    yeni_veri = []
    for bina in locs:
        tuketim = veri_uret(bina['type'], 730)
        yeni_veri.append({
            "id": bina['id'],
            "type": bina['type'],
            "x": bina['x'],
            "y": bina['y'],
            "toplam_tuketim": sum(tuketim),
            "gunluk_tuketimler": tuketim
        })
    
    with open(FILE_CONSUMPTION, 'w', encoding='utf-8') as f:
        json.dump(yeni_veri, f, ensure_ascii=False, indent=2)