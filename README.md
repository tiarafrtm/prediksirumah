
# Prediksi Harga Rumah - Property Price Prediction System

## 📋 Daftar Isi
- [Gambaran Umum](#gambaran-umum)
- [Struktur Proyek](#struktur-proyek)
- [Penjelasan File & Fungsinya](#penjelasan-file--fungsinya)
- [Hubungan Antar File](#hubungan-antar-file)
- [Sistem Machine Learning](#sistem-machine-learning)
- [Cara Kerja Prediksi](#cara-kerja-prediksi)

---

## 📖 Gambaran Umum

Aplikasi web berbasis Flask untuk manajemen properti dan prediksi harga rumah di Prabumulih, Sumatera Selatan. Sistem ini menggunakan:
- **Machine Learning**: Random Forest Regressor untuk prediksi harga
- **AI Integration**: Google Gemini AI untuk pencarian properti natural language
- **Data Storage**: JSON-based file storage

---

## 🗂️ Struktur Proyek

```
.
├── app/                          # Core application package
│   ├── blueprints/              # Flask route handlers
│   │   ├── main.py             # User-facing routes
│   │   ├── admin.py            # Admin panel routes
│   │   └── api.py              # API endpoints
│   ├── services/               # Business logic layer
│   │   ├── ai_service.py       # Gemini AI integration
│   │   └── ml_service.py       # ML prediction service
│   ├── utils/                  # Utility functions
│   ├── config.py               # App configuration
│   └── models.py               # Data models & repositories
├── data/                        # Data storage
│   ├── properties.json         # Property database
│   └── base_prices.json        # Base price settings
├── models/                      # ML models
│   └── price_model.pkl         # Trained Random Forest model
├── static/                      # Static assets
│   └── images/                 # Property images
├── templates/                   # HTML templates
│   ├── admin/                  # Admin panel templates
│   └── [user templates]        # User-facing templates
└── main.py                      # Application entry point
```

---

## 📄 Penjelasan File & Fungsinya

### **1. Core Application Files**

#### `main.py` (Entry Point)
- **Fungsi**: Titik masuk utama aplikasi
- **Tugas**:
  - Membuat Flask app menggunakan factory pattern
  - Menginisialisasi ML model saat startup
  - Menjalankan server pada port 5000

#### `app/__init__.py` (App Factory)
- **Fungsi**: Factory untuk membuat Flask application instance
- **Tugas**:
  - Register blueprints (main, admin, api)
  - Konfigurasi app settings
  - Setup secret key dan upload folder

#### `app/config.py` (Configuration)
- **Fungsi**: Centralized configuration management
- **Tugas**:
  - Menyimpan konstanta aplikasi (API keys, upload folder)
  - Mendefinisikan feature columns untuk ML model (10 fitur):
    - `luas_tanah`, `luas_bangunan`, `kamar_tidur`, `kamar_mandi`
    - `carport`, `tahun_dibangun`, `lantai`
    - `jenis_jalan_encoded`, `kondisi_encoded`, `sertifikat_encoded`
  - Menyimpan mapping untuk encoding categorical values

---

### **2. Blueprints (Route Handlers)**

#### `app/blueprints/main.py` (User Routes)
- **Fungsi**: Handle routes untuk user-facing pages
- **Routes**:
  - `/` - Homepage dengan featured properties
  - `/properties` - Listing properti dengan filter & pagination
  - `/property/<id>` - Detail properti + similar properties
  - `/predict` - Form prediksi harga dengan ML

#### `app/blueprints/admin.py` (Admin Routes)
- **Fungsi**: Handle routes untuk admin panel
- **Routes**:
  - `/admin/` - Dashboard dengan statistik
  - `/admin/properties` - Manajemen properti
  - `/admin/add_property` - Tambah properti baru
  - `/admin/edit_property/<id>` - Edit properti
  - `/admin/delete_property/<id>` - Hapus properti
  - `/admin/ml-prediction` - Dashboard analisis ML

#### `app/blueprints/api.py` (API Endpoints)
- **Fungsi**: REST API untuk komunikasi AJAX
- **Endpoints**:
  - `POST /api/search_properties` - AI-powered search
  - `POST /api/predict` - Price prediction API
  - `GET /api/properties` - Get all properties

---

### **3. Services (Business Logic)**

#### `app/services/ml_service.py` (ML Service)
- **Fungsi**: Core ML prediction service
- **Class**: `MLPredictionService`
- **Methods Utama**:
  
  **a. `prepare_ml_data()`**
  - Menyiapkan dataset dari properties.json
  - Ekstrak 10 fitur + harga target
  - Return DataFrame untuk training
  
  **b. `train_model()`**
  - Train Random Forest Regressor
  - Menggunakan StandardScaler untuk normalisasi
  - Save model ke `models/price_model.pkl`
  
  **c. `load_model()`**
  - Load trained model dari file
  - Auto-train jika model tidak ada
  
  **d. `predict_price()`**
  - Prediksi harga berdasarkan input user
  - Return predicted price
  
  **e. `get_model_metrics()`**
  - Hitung metrics: R² Score, MAE, Accuracy
  - Ekstrak feature importance
  - Return metrics untuk dashboard admin

#### `app/services/ai_service.py` (AI Service)
- **Fungsi**: Integrasi dengan Google Gemini AI
- **Class**: `AIPropertySearch`
- **Method**: `search_properties(query)`
  - Parse natural language query
  - Ekstrak criteria (budget, bedrooms, location)
  - Filter properties berdasarkan AI analysis
  - Return matched properties + explanation

---

### **4. Models & Repositories**

#### `app/models.py` (Data Layer)
- **Fungsi**: Data access layer dan helper functions
- **Classes**:
  
  **a. `PropertyRepository`**
  - `load_properties()` - Load dari JSON
  - `save_properties()` - Save ke JSON
  - `get_property_by_id()` - Get by ID
  - `add_property()` - Tambah properti
  - `update_property()` - Update properti
  - `delete_property()` - Hapus properti
  
  **b. `BasePriceRepository`**
  - `load_base_prices()` - Load base price settings
  - `save_base_prices()` - Save settings
  
  **c. `encode_categorical()`**
  - Helper function untuk encode categorical values
  - Mengubah string menjadi numeric (0, 1, 2)

---

### **5. Templates**

#### Admin Templates (`templates/admin/`)
- `base.html` - Base template admin panel
- `dashboard.html` - Admin dashboard dengan stats
- `properties.html` - Tabel manajemen properti
- `ml_prediction.html` - Dashboard analisis ML
- `edit_property.html` - Form edit properti

#### User Templates (`templates/`)
- `base.html` - Base template user
- `index.html` - Homepage dengan search & predict tabs
- `properties.html` - Listing properti
- `property_detail.html` - Detail properti
- `predict.html` - Form prediksi harga

---

## 🔗 Hubungan Antar File

### **Flow 1: User Prediksi Harga**
```
User → templates/predict.html → blueprints/main.py → services/ml_service.py → models/price_model.pkl
                                                    ↓
                                              Return prediction
                                                    ↓
                                          templates/predict.html (show result)
```

**Detail Flow**:
1. User mengisi form di `predict.html`
2. Form POST ke route `/predict` di `main.py`
3. `main.py` memanggil `ml_service.predict_price(property_data)`
4. `ml_service.py`:
   - Load model dari `price_model.pkl`
   - Scale input features dengan StandardScaler
   - Predict menggunakan Random Forest
   - Return predicted price
5. `main.py` render `predict.html` dengan hasil prediksi

---

### **Flow 2: Admin Lihat Analytics ML**
```
Admin → templates/admin/ml_prediction.html → blueprints/admin.py → services/ml_service.py
                                                                   ↓
                                                      get_model_metrics()
                                                                   ↓
                                          Calculate R², MAE, Feature Importance
                                                                   ↓
                                             templates/admin/ml_prediction.html
                                                    (show charts & metrics)
```

**Detail Flow**:
1. Admin akses `/admin/ml-prediction`
2. `admin.py` memanggil `ml_service.get_model_metrics()`
3. `ml_service.py`:
   - Load data dari `data/properties.json` via `models.py`
   - Prepare features & target
   - Predict semua data untuk evaluasi
   - Hitung metrics (R², MAE, Accuracy)
   - Ekstrak feature importance dari Random Forest
   - Return metrics dictionary
4. `admin.py` pass metrics ke template
5. `ml_prediction.html` tampilkan chart & metrics

---

### **Flow 3: Admin Tambah Properti**
```
Admin → templates/admin/dashboard.html → blueprints/admin.py → models.py → data/properties.json
                                                             ↓
                                                    services/ml_service.py
                                                             ↓
                                                       train_model()
                                                             ↓
                                                   models/price_model.pkl
```

**Detail Flow**:
1. Admin submit form tambah properti
2. `admin.py` handle POST `/admin/add_property`
3. Save image ke `static/images/`
4. `admin.py` panggil `PropertyRepository.add_property()`
5. `models.py` save ke `data/properties.json`
6. `admin.py` panggil `ml_service.train_model()`
7. Model di-retrain dengan data baru
8. Save model baru ke `models/price_model.pkl`

---

## 🤖 Sistem Machine Learning

### **Random Forest Regressor**

#### **Apa itu Random Forest?**
Random Forest adalah ensemble learning method yang menggunakan multiple decision trees untuk prediksi. Setiap tree di-train dengan subset data yang berbeda (bootstrap sampling).

#### **Mengapa Random Forest?**
- ✅ Robust terhadap overfitting
- ✅ Handle non-linear relationships
- ✅ Feature importance analysis
- ✅ Tidak perlu feature scaling (tapi kami tetap gunakan untuk konsistensi)
- ✅ Good performance dengan data sedang

#### **Model Configuration**
```python
RandomForestRegressor(
    n_estimators=100,    # 100 decision trees
    random_state=42      # Reproducible results
)
```

---

### **Feature Engineering**

#### **10 Features yang Digunakan:**

**1. Numerical Features (7 features):**
- `luas_tanah` - Luas tanah (m²)
- `luas_bangunan` - Luas bangunan (m²)
- `kamar_tidur` - Jumlah kamar tidur
- `kamar_mandi` - Jumlah kamar mandi
- `carport` - Jumlah carport
- `tahun_dibangun` - Tahun dibangun
- `lantai` - Jumlah lantai

**2. Categorical Features (3 features, di-encode):**
- `jenis_jalan_encoded`:
  - gang_kecil → 0
  - jalan_sedang → 1
  - jalan_besar → 2

- `kondisi_encoded`:
  - butuh_renovasi → 0
  - renovasi_ringan → 1
  - baik → 2
  - baru → 3

- `sertifikat_encoded`:
  - girik → 0
  - hgb → 1
  - shm → 2

#### **Fitur yang Dihapus (Konsistensi):**
- ❌ `jarak_sekolah` - Tidak ada input di form
- ❌ `jarak_rs` - Tidak ada input di form
- ❌ `jarak_pasar` - Tidak ada input di form

---

### **Preprocessing Pipeline**

#### **1. Data Preparation (`prepare_ml_data()`)**
```python
# Load properties dari JSON
properties = PropertyRepository.load_properties()

# Ekstrak features + target
for property in properties:
    features = [
        luas_tanah, luas_bangunan, kamar_tidur, kamar_mandi,
        carport, tahun_dibangun, lantai,
        encode_jenis_jalan, encode_kondisi, encode_sertifikat
    ]
    target = harga
    
# Create DataFrame
df = pd.DataFrame(data, columns=FEATURE_COLUMNS + ['harga'])
```

#### **2. Feature Scaling**
```python
# Normalisasi features dengan StandardScaler
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# StandardScaler formula:
# X_scaled = (X - mean) / std_deviation
```

**Mengapa Scaling?**
- Membuat semua features dalam range yang sama
- Meningkatkan konvergensi training
- Mencegah features dengan nilai besar mendominasi

#### **3. Model Training**
```python
model = RandomForestRegressor(n_estimators=100, random_state=42)
model.fit(X_scaled, y)

# Save model & scaler
pickle.dump({'model': model, 'scaler': scaler}, file)
```

---

## 🎯 Cara Kerja Prediksi

### **A. Prediksi Harga (User Flow)**

#### **Step 1: User Input**
User mengisi form di `/predict`:
- Luas tanah: 100 m²
- Luas bangunan: 80 m²
- Kamar tidur: 3
- Kamar mandi: 2
- Carport: 1
- Tahun dibangun: 2020
- Lantai: 1
- Jenis jalan: jalan_sedang
- Kondisi: baik
- Sertifikat: hgb

#### **Step 2: Feature Extraction**
```python
features = [
    100,  # luas_tanah
    80,   # luas_bangunan
    3,    # kamar_tidur
    2,    # kamar_mandi
    1,    # carport
    2020, # tahun_dibangun
    1,    # lantai
    1,    # jenis_jalan_encoded (jalan_sedang)
    2,    # kondisi_encoded (baik)
    1     # sertifikat_encoded (hgb)
]
```

#### **Step 3: Preprocessing**
```python
# Load trained scaler
features_scaled = scaler.transform([features])

# Contoh hasil scaling (nilai akan berbeda):
# [0.23, -0.45, 0.12, 0.67, -0.34, 0.89, -0.12, 0.45, 0.23, 0.11]
```

#### **Step 4: Prediction**
```python
# Load trained Random Forest model
predicted_price = model.predict(features_scaled)[0]

# Random Forest process:
# 1. Input masuk ke 100 decision trees
# 2. Setiap tree memberikan prediksi
# 3. Hasil akhir = rata-rata dari 100 prediksi

# Output: Rp 850.000.000
```

#### **Step 5: Price Range Calculation**
```python
# Hitung range ±20%
variation = predicted_price * 0.2

price_range = {
    'min_price': predicted_price - variation,    # Rp 680.000.000
    'max_price': predicted_price + variation,    # Rp 1.020.000.000
    'predicted_price': predicted_price          # Rp 850.000.000
}
```

#### **Step 6: Find Similar Properties**
```python
# Cari properti dalam range ±30% dari prediksi
tolerance = predicted_price * 0.3
min_price = predicted_price - tolerance  # Rp 595.000.000
max_price = predicted_price + tolerance  # Rp 1.105.000.000

# Filter properties
similar = [p for p in all_properties 
           if min_price <= p['harga'] <= max_price]

# Sort by price difference
similar.sort(key=lambda p: abs(p['harga'] - predicted_price))
return similar[:6]  # Top 6 most similar
```

---

### **B. ML Analytics Dashboard (Admin Flow)**

#### **Step 1: Load Model & Data**
```python
# Load trained model
model = load_model()
scaler = load_scaler()

# Load all property data
df = prepare_ml_data()
X = df[FEATURE_COLUMNS]
y = df['harga']
```

#### **Step 2: Make Predictions on Training Data**
```python
# Scale features
X_scaled = scaler.transform(X)

# Predict all data
y_pred = model.predict(X_scaled)

# Example:
# y_actual = [800M, 1.2B, 650M, ...]
# y_pred   = [820M, 1.15B, 680M, ...]
```

#### **Step 3: Calculate Metrics**

**a. R² Score (Coefficient of Determination)**
```python
r2 = r2_score(y_actual, y_pred)

# Formula: R² = 1 - (SS_res / SS_tot)
# SS_res = Sum of squared residuals
# SS_tot = Total sum of squares

# Interpretation:
# R² = 0.85 → Model explains 85% variance in price
# R² = 1.0  → Perfect prediction
# R² = 0.0  → Model no better than mean
```

**b. Mean Absolute Error (MAE)**
```python
mae = mean_absolute_error(y_actual, y_pred)

# Formula: MAE = (1/n) * Σ|y_actual - y_pred|

# Example:
# Error property 1: |800M - 820M| = 20M
# Error property 2: |1.2B - 1.15B| = 50M
# MAE = (20M + 50M + ...) / n

# Interpretation:
# MAE = 50M → Average prediction error is 50 million
```

**c. Accuracy (Percentage)**
```python
accuracy = r2 * 100

# Convert R² to percentage
# R² = 0.85 → Accuracy = 85%
```

#### **Step 4: Extract Feature Importance**
```python
# Random Forest provides feature importance
importances = model.feature_importances_

# Example output:
# [0.35, 0.28, 0.12, 0.08, 0.05, 0.04, 0.03, 0.02, 0.02, 0.01]
#   ↑     ↑     ↑     ↑
# tanah bangunan KT   KM

# Interpretation:
# - Luas Tanah: 35% importance → Paling berpengaruh
# - Luas Bangunan: 28% importance → Sangat berpengaruh
# - Kamar Tidur: 12% importance → Cukup berpengaruh
# - dll.
```

#### **Step 5: Format for Dashboard**
```python
feature_importance = [
    {'feature': 'Luas Tanah', 'importance': 35.0},
    {'feature': 'Luas Bangunan', 'importance': 28.0},
    {'feature': 'Kamar Tidur', 'importance': 12.0},
    {'feature': 'Kamar Mandi', 'importance': 8.0},
    {'feature': 'Carport', 'importance': 5.0},
    {'feature': 'Tahun Dibangun', 'importance': 4.0},
    {'feature': 'Jumlah Lantai', 'importance': 3.0},
    {'feature': 'Jenis Jalan', 'importance': 2.0},
    {'feature': 'Kondisi Bangunan', 'importance': 2.0},
    {'feature': 'Sertifikat', 'importance': 1.0}
]

metrics = {
    'accuracy': 85.0,           # Akurasi model
    'r2_score': 0.85,          # R² Score
    'mae': 50000000,           # MAE dalam Rupiah
    'feature_importance': [...],
    'total_properties': 150    # Jumlah data training
}
```

#### **Step 6: Visualize in Dashboard**
Template `ml_prediction.html` menampilkan:
- **Metric Cards**: Accuracy, R² Score, MAE
- **Bar Chart**: Feature importance (Chart.js)
- **Model Info**: Algorithm details, training config

---

## 📊 Interpretasi Metrics

### **R² Score (Coefficient of Determination)**
- **Range**: 0.0 - 1.0
- **Ideal**: > 0.80 (sangat baik)
- **Meaning**: Persentase variasi harga yang dijelaskan model

### **Mean Absolute Error (MAE)**
- **Unit**: Rupiah
- **Lower is better**
- **Meaning**: Rata-rata selisih prediksi dengan harga aktual

### **Feature Importance**
- **Range**: 0.0 - 1.0 (atau 0% - 100%)
- **Sum**: Total = 1.0 (100%)
- **Meaning**: Kontribusi setiap fitur dalam prediksi

---

## 🔄 Model Retraining Flow

```
Admin Add Property → save to properties.json → ml_service.train_model()
                                                        ↓
                                              Load all properties
                                                        ↓
                                              Prepare features
                                                        ↓
                                              Train Random Forest
                                                        ↓
                                              Save to price_model.pkl
                                                        ↓
                                              Model ready for prediction
```

**Kapan Model Di-retrain?**
- Setiap kali admin menambah properti baru
- Setiap kali admin update properti existing
- Setiap kali admin hapus properti
- Manual trigger (jika diperlukan)

---

## 🎨 Teknologi yang Digunakan

- **Backend**: Flask 3.1.2
- **ML Framework**: scikit-learn 1.7.2 (Random Forest)
- **AI**: Google Gemini AI
- **Data Storage**: JSON files
- **Frontend**: Bootstrap 5, Chart.js
- **Server**: Gunicorn (production)

---

## 📝 Catatan Penting

1. **Model Version**: Trained dengan scikit-learn 1.5.2, running on 1.7.2 (backward compatible)
2. **Data Minimum**: Butuh minimal 5 properti untuk training model
3. **Feature Consistency**: Semua fitur di model harus ada di form input
4. **Auto-training**: Model otomatis retrain saat data berubah

---

## 🚀 Future Improvements

- [ ] Implementasi Cross-Validation untuk evaluasi lebih robust
- [ ] Hyperparameter tuning (GridSearchCV)
- [ ] Feature engineering tambahan (polynomial features)
- [ ] Model versioning & rollback capability
- [ ] A/B testing untuk compare model performance
