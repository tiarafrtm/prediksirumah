import re
from typing import Dict, List, Any

def extract_search_criteria(query: str) -> Dict[str, Any]:
    """
    Extract search criteria from user query using enhanced NLP patterns.
    Menggabungkan pola dari versi lengkap (luas tanah, kondisi, sertifikat, dll)
    dengan daftar kelurahan dan kecamatan dari proyek utama.
    """
    query_lower = query.lower().strip()
    criteria = {}

    # Normalisasi frasa umum
    query_lower = re.sub(r'\b(ada\s*ga|ada\s*tidak|ada\s*ngga|ada\s*enggak)\b', '', query_lower)
    query_lower = re.sub(r'\b(kalau|kalo|gimana|bagaimana|berapa)\b', '', query_lower)
    query_lower = re.sub(r'\b(rumah|properti|yang|dengan|punya|memiliki|untuk|saya|mau|ingin|cari|mencari|butuh)\b', ' ', query_lower)
    query_lower = query_lower.strip()

    # Budget (±30%)
    budget_patterns = [
        (r'(\d+)\s*jutaan', 1000000),
        (r'(\d+)\s*juta', 1000000),
        (r'kisaran\s*(\d+)', 1000000),
        (r'budget\s*(\d+)', 1000000),
        (r'(\d+)\s*m\b', 1000000),
        (r'harga\s*(\d+)', 1000000),
        (r'(\d+)\s*milyar', 1000000000),
    ]

    for pattern, multiplier in budget_patterns:
        matches = re.findall(pattern, query_lower)
        if matches:
            budget = int(matches[0]) * multiplier
            criteria['budget'] = budget
            criteria['budget_range'] = (budget * 0.7, budget * 1.3)
            break

    # Jumlah kamar tidur
    room_patterns = [
        r'(\d+)\s*kamar\s*tidur',
        r'(\d+)\s*kt\b',
        r'kt\s*(\d+)',
        r'(\d+)\s*bedroom',
        r'(\d+)\s*kamar(?!\s*mandi)',
    ]
    for pattern in room_patterns:
        matches = re.findall(pattern, query_lower)
        if matches:
            criteria['kamar_tidur'] = int(matches[0])
            break

    # Jumlah kamar mandi
    bathroom_patterns = [
        r'(\d+)\s*kamar\s*mandi',
        r'(\d+)\s*km\b',
        r'km\s*(\d+)',
        r'(\d+)\s*bathroom',
        r'(\d+)\s*wc\b',
        r'wc\s*(\d+)',
    ]
    for pattern in bathroom_patterns:
        matches = re.findall(pattern, query_lower)
        if matches:
            criteria['kamar_mandi'] = int(matches[0])
            break

    # Luas tanah
    luas_tanah_patterns = [
        r'(\d+)\s*m2?\s*tanah',
        r'tanah\s*(\d+)\s*m2?',
        r'luas\s*tanah\s*(\d+)',
        r'(\d+)\s*meter\s*tanah',
    ]
    for pattern in luas_tanah_patterns:
        matches = re.findall(pattern, query_lower)
        if matches:
            criteria['min_luas_tanah'] = int(matches[0])
            break

    # Luas bangunan
    luas_bangunan_patterns = [
        r'(\d+)\s*m2?\s*bangunan',
        r'bangunan\s*(\d+)\s*m2?',
        r'luas\s*bangunan\s*(\d+)',
        r'(\d+)\s*meter\s*bangunan',
    ]
    for pattern in luas_bangunan_patterns:
        matches = re.findall(pattern, query_lower)
        if matches:
            criteria['min_luas_bangunan'] = int(matches[0])
            break

    # Carport / garasi
    carport_patterns = [
        r'(\d+)\s*carport',
        r'carport\s*(\d+)',
        r'(\d+)\s*garasi',
        r'garasi\s*(\d+)',
    ]
    for pattern in carport_patterns:
        matches = re.findall(pattern, query_lower)
        if matches:
            criteria['min_carport'] = int(matches[0])
            break

    # Kondisi rumah
    if any(term in query_lower for term in ['baru', 'new', 'brand new']):
        criteria['kondisi'] = 'baru'
    elif any(term in query_lower for term in ['baik', 'good', 'bagus']):
        criteria['kondisi'] = 'baik'
    elif any(term in query_lower for term in ['renovasi', 'butuh renovasi']):
        criteria['kondisi'] = 'butuh_renovasi'

    # Sertifikat
    if any(term in query_lower for term in ['shm', 'sertifikat hak milik']):
        criteria['sertifikat'] = 'SHM'
    elif any(term in query_lower for term in ['hgb', 'hak guna bangunan']):
        criteria['sertifikat'] = 'HGB'

    # Lokasi (kelurahan & kecamatan)
    kelurahan_list = [
        'majasari', 'sukaraja', 'gunung ibul', 'gunungibul', 'patih galung',
        'wonosari', 'gunung kemala', 'sukajadi', 'karang bindu', 'tanjung telang',
        'tanjung raman', 'cambai', 'muara dua', 'anak petai', 'pangkul', 
        'karang jaya', 'gunung ibul barat', 'mangga'
    ]
    kecamatan_list = [
        'prabumulih selatan', 'prabumulih timur', 'prabumulih barat',
        'prabumulih utara', 'cambai', 'rambang kapak tengah'
    ]

    for kelurahan in kelurahan_list:
        if kelurahan in query_lower:
            criteria['kelurahan'] = kelurahan.replace('gunungibul', 'gunung ibul').title()
            break

    if 'kelurahan' not in criteria:
        for kecamatan in kecamatan_list:
            if kecamatan in query_lower:
                criteria['kecamatan'] = kecamatan.title()
                break

    # Preferensi harga
    if any(term in query_lower for term in ['murah', 'termurah', 'paling murah', 'cheap']):
        criteria['price_preference'] = 'low'
    elif any(term in query_lower for term in ['mahal', 'termahal', 'mewah', 'luxury']):
        criteria['price_preference'] = 'high'

    # Preferensi ukuran
    if any(term in query_lower for term in ['besar', 'luas', 'big', 'large']):
        criteria['size_preference'] = 'large'
    elif any(term in query_lower for term in ['kecil', 'small', 'compact']):
        criteria['size_preference'] = 'small'

    return criteria


def calculate_property_score(prop: Dict, criteria: Dict[str, Any]) -> float:
    """Hitung skor relevansi properti terhadap kriteria pencarian."""
    score = 0.0

    # Harga
    if 'budget' in criteria:
        budget = criteria['budget']
        prop_price = prop.get('harga', 0)
        if prop_price > 0:
            price_diff_percent = abs(prop_price - budget) / budget
            if price_diff_percent <= 0.1:
                score += 40
            elif price_diff_percent <= 0.3:
                score += 30
            elif price_diff_percent <= 0.5:
                score += 20
            elif price_diff_percent <= 0.8:
                score += 10

    # Kamar tidur
    if 'kamar_tidur' in criteria:
        prop_rooms = prop.get('kamar_tidur', 0)
        required_rooms = criteria['kamar_tidur']
        if prop_rooms == required_rooms:
            score += 25
        elif abs(prop_rooms - required_rooms) == 1:
            score += 12

    # Kamar mandi
    if 'kamar_mandi' in criteria:
        prop_bathrooms = prop.get('kamar_mandi', 0)
        required_bathrooms = criteria['kamar_mandi']
        if prop_bathrooms == required_bathrooms:
            score += 15
        elif abs(prop_bathrooms - required_bathrooms) == 1:
            score += 7

    # Luas tanah / bangunan
    if 'min_luas_tanah' in criteria and prop.get('luas_tanah', 0) >= criteria['min_luas_tanah']:
        score += 10
    if 'min_luas_bangunan' in criteria and prop.get('luas_bangunan', 0) >= criteria['min_luas_bangunan']:
        score += 10

    # Lokasi
    if 'kelurahan' in criteria and prop.get('kelurahan', '').lower() == criteria['kelurahan'].lower():
        score += 20
    if 'kecamatan' in criteria and prop.get('kecamatan', '').lower() == criteria['kecamatan'].lower():
        score += 15

    # Kondisi & sertifikat
    if 'kondisi' in criteria and criteria['kondisi'].lower() in prop.get('kondisi', '').lower():
        score += 10
    if 'sertifikat' in criteria and criteria['sertifikat'].lower() in prop.get('sertifikat', '').lower():
        score += 10

    return score


def filter_properties_strict(properties: List[Dict], criteria: Dict[str, Any]) -> List[Dict]:
    """
    Filter properti dengan kombinasi filter keras dan sistem skor relevansi.
    """
    if not criteria:
        return [p for p in properties if p.get('status') == 'available']

    # --- FILTER KERAS TERLEBIH DAHULU ---
    hard_filtered = []
    for prop in properties:
        if prop.get('status') != 'available':
            continue

        # Lokasi prioritas tinggi
        if 'kelurahan' in criteria and prop.get('kelurahan', '').lower() != criteria['kelurahan'].lower():
            continue
        if 'kecamatan' in criteria and prop.get('kecamatan', '').lower() != criteria['kecamatan'].lower():
            continue

        # Jumlah kamar
        if 'kamar_tidur' in criteria and prop.get('kamar_tidur', 0) != criteria['kamar_tidur']:
            continue

        # Budget keras
        if 'budget_range' in criteria:
            min_b, max_b = criteria['budget_range']
            harga = prop.get('harga', 0)
            if harga < min_b or harga > max_b:
                continue

        # Sertifikat & kondisi
        if 'sertifikat' in criteria and criteria['sertifikat'].lower() not in prop.get('sertifikat', '').lower():
            continue
        if 'kondisi' in criteria and criteria['kondisi'].lower() not in prop.get('kondisi', '').lower():
            continue

        # Luas tanah & bangunan minimal
        if 'min_luas_tanah' in criteria and prop.get('luas_tanah', 0) < criteria['min_luas_tanah']:
            continue
        if 'min_luas_bangunan' in criteria and prop.get('luas_bangunan', 0) < criteria['min_luas_bangunan']:
            continue

        hard_filtered.append(prop)

    # Gunakan hasil keras kalau ada, agar cepat
    base_properties = hard_filtered if len(hard_filtered) > 0 else [p for p in properties if p.get('status') == 'available']

    # --- SCORING UNTUK URUTAN HASIL ---
    scored_properties = []
    for prop in base_properties:
        score = calculate_property_score(prop, criteria)
        if 'min_carport' in criteria and prop.get('carport', 0) < criteria['min_carport']:
            continue
        scored_properties.append({'property': prop, 'score': score})

    scored_properties.sort(key=lambda x: x['score'], reverse=True)
    filtered = [x['property'] for x in scored_properties]

    # --- SORTING TAMBAHAN BERDASARKAN PREFERENSI ---
    if 'price_preference' in criteria:
        if criteria['price_preference'] == 'low':
            filtered.sort(key=lambda p: p.get('harga', float('inf')))
        elif criteria['price_preference'] == 'high':
            filtered.sort(key=lambda p: p.get('harga', 0), reverse=True)

    if 'size_preference' in criteria:
        if criteria['size_preference'] == 'large':
            filtered.sort(key=lambda p: p.get('luas_tanah', 0) + p.get('luas_bangunan', 0), reverse=True)
        elif criteria['size_preference'] == 'small':
            filtered.sort(key=lambda p: p.get('luas_tanah', 0) + p.get('luas_bangunan', 0))

    return filtered


def is_property_related_query(query: str) -> bool:
    """Cek apakah query berhubungan dengan properti."""
    property_keywords = [
        'rumah', 'juta', 'kamar', 'budget', 'luas', 'sekolah', 'hospital', 'pasar', 
        'properti', 'beli', 'cari', 'house', 'bedroom', 'bathroom', 'price', 'search',
        'carport', 'garasi', 'tanah', 'bangunan', 'sertifikat', 'kelurahan', 'alamat',
        'kt', 'km', 'wc', 'm2', 'meter', 'dekat', 'deket', 'jarak', 'kondisi',
        'shm', 'hgb', 'tahun', 'dibangun', 'renovasi', 'mandi', 'tidur', 'ada',
        'di', 'daerah', 'wilayah', 'area', 'lokasi', 'kecamatan',
        'mencari', 'sedang', 'butuh', 'ingin', 'perlu', 'mau',
        # Kelurahan & Kecamatan keywords
        'majasari', 'sukaraja', 'gunung ibul', 'patih galung', 'wonosari',
        'gunung kemala', 'sukajadi', 'karang bindu', 'tanjung telang', 'tanjung raman',
        'cambai', 'muara dua', 'anak petai', 'pangkul', 'karang jaya', 'gunung ibul barat', 'mangga',
        'prabumulih selatan', 'prabumulih timur', 'prabumulih barat', 
        'prabumulih utara', 'rambang kapak tengah'
    ]
    query_lower = query.lower()
    return any(keyword in query_lower for keyword in property_keywords)
