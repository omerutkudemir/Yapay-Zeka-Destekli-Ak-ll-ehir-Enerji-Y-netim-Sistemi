from flask import Flask, jsonify, request, render_template
from flask_cors import CORS
import modules.sturucture_data_provider as provider
import modules.shortest_path_algorithm as network
import modules.ml_model as ai
import modules.energy_grid as grid_manager
import numpy as np

app = Flask(__name__)
CORS(app)

# --- BAŞLANGIÇ YÜKLEMELERİ ---
print("Sistem başlatılıyor, veriler yükleniyor...")
try:
    sehir_verisi = provider.verileri_yukle()
    sehir_agi = network.ag_haritasi_olustur(sehir_verisi)
    energy_mgr = grid_manager.EnergyGridManager()
except Exception as e:
    print(f"HATA: Veriler yüklenirken sorun oluştu: {e}")
    sehir_verisi = []
    sehir_agi = {}
    energy_mgr = None

def bina_durumu_hesapla(bina):
    """
    Binanın durumunu belirler (Normal/Kritik/Kesik).
    """
    veriler = bina.get('gunluk_tuketimler', [])
    if not veriler:
        return "NORMAL"
    
    son_veri = veriler[-1]
    
    if son_veri == 0:
        return "KESIK"
    
    # Burada ML modelini kullanabiliriz ama görsel hız için basit mantık yeterli
    gecmis = veriler[-30:]
    ortalama = sum(gecmis) / len(gecmis) if len(gecmis) > 0 else 1
    
    if son_veri > (ortalama * 2.5):
        return "ANORMAL"
    
    return "NORMAL"

# --- API ENDPOINTLERİ ---

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/city', methods=['GET'])
def get_city_map():
    nodes = []
    edges = []
    
    for bina in sehir_verisi:
        durum = bina_durumu_hesapla(bina)
        x_coord = bina.get('x', bina.get('konum', {}).get('x', 0))
        y_coord = bina.get('y', bina.get('konum', {}).get('y', 0))
        
        nodes.append({
            "id": bina['id'],
            "label": f"{bina['type']}\n(ID: {bina['id']})",
            "type": bina['type'],
            "x": x_coord, 
            "y": y_coord,
            "status": durum,
            "last_consumption": bina['gunluk_tuketimler'][-1] if bina.get('gunluk_tuketimler') else 0
        })

    visited_edges = set()
    for source_id, komsular in sehir_agi.items():
        if source_id == 0: continue 
        for mesafe, target_id in komsular:
            edge_key = tuple(sorted((source_id, target_id)))
            if edge_key not in visited_edges and target_id != 0:
                edges.append({
                    "from": source_id,
                    "to": target_id,
                    "length": mesafe
                })
                visited_edges.add(edge_key)

    return jsonify({"nodes": nodes, "edges": edges})

@app.route('/api/predict/<int:bina_id>', methods=['GET'])
def predict(bina_id):
    bina = next((b for b in sehir_verisi if b['id'] == bina_id), None)
    if not bina:
        return jsonify({"error": "Bina bulunamadı"}), 404
    
    try:
        # HATA DÜZELTİLDİ: Satırlar ayrıldı ve bina_id parametresi eklendi
        tahminler = ai.gelecek_tahmin_et(bina_id, bina['gunluk_tuketimler'], 10)
        
        return jsonify({
            "bina_id": bina_id,
            "tahminler": tahminler
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/add-data', methods=['POST'])
def add_data():
    try:
        data = request.json
        bina_id = int(data.get('id'))
        yeni_deger = int(data.get('value'))
        
        bina = next((b for b in sehir_verisi if b['id'] == bina_id), None)
        if not bina:
            return jsonify({"error": "Bina bulunamadı"}), 404

        # Hızlı ML Analizi (Eğitilmiş modelden)
        analiz_sonucu = ai.anomali_kontrol(bina_id, bina['gunluk_tuketimler'], yeni_deger)
        
        bina['gunluk_tuketimler'].append(yeni_deger)
        if 'toplam_tuketim' in bina:
            bina['toplam_tuketim'] += yeni_deger
        else:
            bina['toplam_tuketim'] = sum(bina['gunluk_tuketimler'])

        provider.verileri_kaydet(sehir_verisi)
        
        return jsonify({
            "message": "Veri kaydedildi",
            "analiz": analiz_sonucu,
            "yeni_durum": bina_durumu_hesapla(bina)
        })
    except Exception as e:
        return jsonify({"error": f"İşlem hatası: {str(e)}"}), 500

@app.route('/api/cut-power', methods=['POST'])
def cut_power():
    try:
        data = request.json
        bina_id = int(data.get('id'))
        
        rota, mesafe = network.en_kisa_rota_bul(bina_id, sehir_agi)
        
        if rota:
            bina = next((b for b in sehir_verisi if b['id'] == bina_id), None)
            if bina:
                bina['gunluk_tuketimler'].append(0)
                provider.verileri_kaydet(sehir_verisi)
                provider.log_kesinti(bina_id, bina['type'], rota)
                
                return jsonify({
                    "success": True,
                    "rota": rota,
                    "mesafe": mesafe,
                    "message": f"Elektrik kesildi! Sinyal rotası: {rota}"
                })
        
        return jsonify({"success": False, "message": "Binaya ulaşılamıyor (Menzil dışı)!"}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/grid-status', methods=['GET'])
def get_grid_status():
    if not energy_mgr:
        return jsonify({"error": "Enerji Modülü Başlatılamadı"}), 500

    total_demand = 0
    for bina in sehir_verisi:
        if bina.get('gunluk_tuketimler'):
            total_demand += bina['gunluk_tuketimler'][-1]
            
    grid_data = energy_mgr.get_production_status(total_demand)
    
    return jsonify({
        "total_demand": total_demand,
        "production": grid_data,
        "carbon_intensity": calculate_carbon(grid_data['mix'])
    })

def calculate_carbon(mix):
    factors = {
        "Güneş": 0, "Rüzgar": 0, "Jeotermal": 5, "Hidroelektrik": 10,
        "Doğalgaz": 400, "Kömür": 900
    }
    total_emission = sum(mix[k] * factors.get(k, 0) for k in mix)
    return total_emission

if __name__ == '__main__':
    app.run(debug=True, port=5000)