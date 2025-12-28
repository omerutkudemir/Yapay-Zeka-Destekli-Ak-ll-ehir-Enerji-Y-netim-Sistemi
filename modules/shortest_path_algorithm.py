import math
import heapq

def ag_haritasi_olustur(binalar_listesi):
    """Her binanın en yakın 3 komşusunu bulur."""
    # Listeyi ID tabanlı sözlüğe çevir ve Merkezi ekle
    nodes = {b['id']: b for b in binalar_listesi}
    nodes[0] = {"id": 0, "x": 0, "y": 0, "type": "MERKEZ"}
    
    komsuluk_listesi = {}
    ids = list(nodes.keys())
    
    for id1 in ids:
        mesafeler = []
        n1 = nodes[id1]
        x1 = n1.get('x', n1.get('konum', {}).get('x', 0))
        y1 = n1.get('y', n1.get('konum', {}).get('y', 0))

        for id2 in ids:
            if id1 == id2: continue
            n2 = nodes[id2]
            x2 = n2.get('x', n2.get('konum', {}).get('x', 0))
            y2 = n2.get('y', n2.get('konum', {}).get('y', 0))
            
            dist = math.sqrt((x1-x2)**2 + (y1-y2)**2)
            mesafeler.append((dist, id2))
        
        mesafeler.sort(key=lambda x: x[0])
        komsuluk_listesi[id1] = mesafeler[:3] # En yakın 3 komşu
        
    return komsuluk_listesi

def en_kisa_rota_bul(hedef_id, komsuluk_haritasi):
    """Dijkstra ile en kısa rotayı bulur."""
    baslangic = 0
    pq = [(0, baslangic, [])] # (mesafe, node_id, yol)
    visited = set()
    
    while pq:
        dist, current, path = heapq.heappop(pq)
        
        if current in visited: continue
        visited.add(current)
        
        path = path + [current]
        
        if current == hedef_id:
            return path, dist
        
        if current in komsuluk_haritasi:
            for mesafe, komsu_id in komsuluk_haritasi[current]:
                if komsu_id not in visited:
                    heapq.heappush(pq, (dist + mesafe, komsu_id, path))
                    
    return None, 0