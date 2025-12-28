import random
import time
import math

class EnergyGridManager:
    def __init__(self):
        # Üretim Kapasiteleri (kW cinsinden maksimum değerler)
        self.capacities = {
            "Güneş": 5000,      # Gündüz maksimum
            "Rüzgar": 4000,     # Rüzgarlı havada maksimum
            "Jeotermal": 2000,  # Sabit (Base Load)
            "Hidroelektrik": 3000, # Yarı-Yenilenebilir (Baraj)
            "Doğalgaz": 10000,  # Kirli (Yedek 1)
            "Kömür": 15000      # Çok Kirli (Yedek 2 - Son çare)
        }
        
        # Simülasyon saati (Güneş için)
        self.sim_hour = 6 # Sabah 6'dan başlasın

    def get_production_status(self, total_demand):
        """
        Şehrin toplam talebini (total_demand) alır ve
        öncelik sırasına göre kaynaklara paylaştırır.
        """
        
        # 1. Saat Simülasyonu (Her çağrıda 10 dk ilerlesin)
        self.sim_hour = (self.sim_hour + 0.1) % 24
        
        # 2. Anlık Yenilenebilir Üretimi Hesapla (Hava Durumu Simülasyonu)
        
        # GÜNEŞ: Sadece 06:00 - 19:00 arası, öğlen pik yapar (Sinus dalgası)
        solar_output = 0
        if 6 < self.sim_hour < 19:
            # Sinüs dalgası ile öğlen tepesi oluşturma
            factor = math.sin((self.sim_hour - 6) * (math.pi / 13)) 
            solar_output = int(self.capacities["Güneş"] * factor * random.uniform(0.8, 1.0))

        # RÜZGAR: Tamamen rastgele dalgalanma
        wind_output = int(self.capacities["Rüzgar"] * random.uniform(0.2, 0.9))

        # JEOTERMAL: Sabit ve kararlı
        geo_output = int(self.capacities["Jeotermal"] * random.uniform(0.95, 1.0))
        
        # HİDRO: İhtiyaca göre devreye girer ama doğaldır
        hydro_capacity = self.capacities["Hidroelektrik"]

        # 3. Yük Dağıtımı (Load Balancing Algorithm)
        # Sıralama: Güneş -> Rüzgar -> Jeotermal -> Hidro -> Gaz -> Kömür
        
        production_mix = {}
        remaining_demand = total_demand

        # A. Güneş
        used = min(remaining_demand, solar_output)
        production_mix["Güneş"] = used
        remaining_demand -= used

        # B. Rüzgar
        used = min(remaining_demand, wind_output)
        production_mix["Rüzgar"] = used
        remaining_demand -= used

        # C. Jeotermal
        used = min(remaining_demand, geo_output)
        production_mix["Jeotermal"] = used
        remaining_demand -= used

        # D. Hidro (Yenilenebilirlerin son kalesi)
        hydro_output = min(hydro_capacity, remaining_demand) # Sadece ihtiyaç kadar üret
        production_mix["Hidroelektrik"] = hydro_output
        remaining_demand -= hydro_output

        # --- BURADAN SONRASI KİRLİ ENERJİ ---
        
        # E. Doğalgaz (Daha az zararlı fosil)
        gas_used = min(self.capacities["Doğalgaz"], remaining_demand)
        production_mix["Doğalgaz"] = gas_used
        remaining_demand -= gas_used

        # F. Kömür (En zararlı fosil - Son çare)
        coal_used = min(self.capacities["Kömür"], remaining_demand)
        production_mix["Kömür"] = coal_used
        remaining_demand -= coal_used

        # Şebeke Sağlığı
        # Eğer hala talep varsa (remaining > 0), şehirde elektrik kesintisi (Blackout) riski vardır.
        grid_status = "STABLE"
        if remaining_demand > 0:
            grid_status = "CRITICAL_OVERLOAD" # Yetmedi!
        elif coal_used > 0:
            grid_status = "DIRTY" # Kömür yaktık
        elif gas_used > 0:
            grid_status = "MODERATE" # Gaz yaktık
        else:
            grid_status = "GREEN" # %100 Temiz Enerji!

        return {
            "mix": production_mix,
            "sim_time": f"{int(self.sim_hour):02d}:{int((self.sim_hour%1)*60):02d}",
            "status": grid_status,
            "solar_potential": solar_output, # Grafikte kapasiteyi göstermek için
            "total_produced": total_demand - remaining_demand
        }