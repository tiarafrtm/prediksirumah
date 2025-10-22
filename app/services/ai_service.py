import json
import os
from typing import List, Dict, Optional
from dotenv import load_dotenv
from app.models import PropertyRepository
from app.utils.search_utils import extract_search_criteria, filter_properties_strict, is_property_related_query

# Load environment variables
load_dotenv()

# --- Gemini AI Integration ---
try:
    from google import genai
    from google.genai import types
    api_key = os.getenv("GEMINI_API_KEY")
    if api_key and api_key != "your_gemini_api_key_here":
        client = genai.Client(api_key=api_key)
        GEMINI_AVAILABLE = True
    else:
        raise ValueError("GEMINI_API_KEY not found or not configured")
except Exception as e:
    print(f"Gemini AI not available: {e}")
    GEMINI_AVAILABLE = False
    client = None
    types = None


class AIPropertySearch:
    """AI-powered property search with hybrid deterministic + AI filtering"""

    @staticmethod
    def search_properties(query: str) -> Dict:
        """
        Search properties using hybrid deterministic + AI logic.
        Returns: Dict with properties, explanation, and ai_powered flag.
        """
        query = query.strip()
        if not query:
            return {
                'properties': PropertyRepository.load_properties()[:6],
                'explanation': 'Menampilkan beberapa properti terbaru.',
                'ai_powered': False
            }

        # Step 1: Load properties
        properties = PropertyRepository.load_properties()

        # Step 2: Extract search criteria
        criteria = extract_search_criteria(query)

        # Step 3: Pre-filter using deterministic scoring logic
        pre_filtered = filter_properties_strict(properties, criteria)

        # Step 4: Handle queries not related to property
        if not is_property_related_query(query):
            return {
                'properties': [],
                'explanation': 'Silakan berikan kriteria pencarian properti yang lebih spesifik, seperti budget, jumlah kamar, luas tanah, atau lokasi yang diinginkan.',
                'ai_powered': False
            }

        # Step 5: Try AI refinement (if available)
        if GEMINI_AVAILABLE and client and len(pre_filtered) > 0:
            try:
                ai_result = AIPropertySearch._get_ai_recommendations(query, pre_filtered)
                if ai_result:
                    return ai_result
            except Exception as e:
                print(f"[AI Error] AI filtering failed: {e}")

        # Step 6: Fallback deterministic explanation
        if len(pre_filtered) == 0:
            return {
                'properties': [],
                'explanation': 'Tidak ditemukan properti yang cocok dengan kriteria Anda.',
                'ai_powered': False
            }

        explanation_parts = []
        if 'kelurahan' in criteria:
            explanation_parts.append(f"di daerah {criteria['kelurahan']}")
        elif 'kecamatan' in criteria:
            explanation_parts.append(f"di wilayah {criteria['kecamatan']}")
        if 'budget' in criteria:
            explanation_parts.append(f"dengan budget sekitar Rp {criteria['budget']:,}")
        if 'kamar_tidur' in criteria:
            explanation_parts.append(f"dengan {criteria['kamar_tidur']} kamar tidur")

        explanation = "Ditemukan {} properti {}.".format(
            len(pre_filtered), " ".join(explanation_parts) if explanation_parts else "yang sesuai dengan kriteria Anda"
        )

        return {
            'properties': pre_filtered[:5],
            'explanation': explanation,
            'ai_powered': False
        }

    # -------------------------------------------------------

    @staticmethod
    def _get_ai_recommendations(query: str, filtered_properties: List[Dict]) -> Optional[Dict]:
        """Gunakan Gemini AI untuk memilih properti terbaik dari hasil yang sudah difilter."""
        if not filtered_properties:
            return None

        # Ringkasan properti untuk konteks AI
        property_context = []
        for i, prop in enumerate(filtered_properties):
            context_item = {
                'index': i,
                'alamat': prop.get('alamat', 'N/A'),
                'harga': prop.get('harga', 0),
                'kamar_tidur': prop.get('kamar_tidur', 0),
                'kamar_mandi': prop.get('kamar_mandi', 0),
                'luas_tanah': prop.get('luas_tanah', 0),
                'luas_bangunan': prop.get('luas_bangunan', 0),
                'sertifikat': prop.get('sertifikat', 'Tidak diketahui'),
                'kondisi': prop.get('kondisi', 'Tidak diketahui')
            }
            property_context.append(context_item)

        system_prompt = f"""Anda adalah asisten properti cerdas yang membantu memilih properti TERBAIK dari daftar berikut:

Properti yang tersedia:
{json.dumps(property_context, indent=2)}

Query pengguna: "{query}"

TUGAS:
Pilih maksimal 3 properti TERBAIK dari list di atas yang paling sesuai dengan query.

ATURAN:
- HANYA pilih dari index yang diberikan (0 sampai {len(filtered_properties)-1})
- Jika query menyebut "murah" → pilih harga terendah
- Jika query menyebut "besar" → pilih luas terbesar
- Jika query menyebut "baru" → pilih kondisi 'baru'
- Jika tidak ada preferensi → pilih 2-3 yang paling representatif

Format balasan WAJIB JSON murni:
{{
  "property_indices": [0, 1, 2],
  "explanation": "Penjelasan singkat mengapa properti ini cocok"
}}"""

        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=[types.Content(role="user", parts=[types.Part(text=system_prompt)])]
            )

            if response.text:
                ai_result = json.loads(response.text.strip())
                selected_indices = ai_result.get('property_indices', [])
                explanation = ai_result.get('explanation', 'Beberapa properti paling sesuai dengan preferensi Anda.')

                selected_properties = []
                for idx in selected_indices:
                    if 0 <= idx < len(filtered_properties):
                        selected_properties.append(filtered_properties[idx])

                if selected_properties:
                    return {
                        'properties': selected_properties,
                        'explanation': explanation,
                        'ai_powered': True
                    }
        except (json.JSONDecodeError, Exception) as e:
            print(f"[AI Error] Failed to parse AI response: {e}")

        return None


# -------------------------------------------------------

def gemini_chat_response(message: str, context: Optional[str] = None) -> str:
    """Chatbot percakapan berbasis Gemini AI."""
    if not GEMINI_AVAILABLE or not client:
        return "Maaf, layanan chatbot AI sedang tidak tersedia. Silakan hubungi admin untuk mengkonfigurasi GEMINI_API_KEY."

    try:
        properties = PropertyRepository.load_properties()
        property_context = f"Terdapat {len(properties)} properti dalam database."
        if properties:
            prices = [float(p.get('harga', 0)) for p in properties if p.get('harga')]
            if prices:
                avg_price = sum(prices) / len(prices)
                property_context += f" Harga rata-rata sekitar Rp {avg_price:,.0f}"

        system_prompt = f"""Anda adalah asisten properti pintar yang membantu pengguna mencari, menilai, dan memahami properti.
Konteks: {property_context}

Tugas Anda:
- Membantu pencarian dan rekomendasi properti
- Menjelaskan kisaran harga dan lokasi
- Memberikan insight pasar properti
- Jawab dengan sopan dan informatif dalam Bahasa Indonesia."""

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[
                types.Content(role="user", parts=[types.Part(text=f"{system_prompt}\n\nPertanyaan pengguna: {message}")])
            ]
        )

        return response.text if response.text else "Maaf, saya tidak dapat memproses pertanyaan Anda saat ini."

    except Exception as e:
        print(f"[Chat Error] {e}")
        return "Maaf, terjadi kesalahan pada sistem chatbot. Silakan coba lagi."
