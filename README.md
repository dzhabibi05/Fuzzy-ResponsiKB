# Sistem Penentu Dosis Pupuk Berbasis Logika Fuzzy Mamdani

Sistem ini adalah aplikasi berbasis web yang dibangun menggunakan **Flask (Python)** untuk memprediksi dosis pupuk optimal yang dibutuhkan oleh tanah berdasarkan pembacaan parameter lingkungan. Sistem ini mengimplementasikan metode **Logika Fuzzy Mamdani** untuk mengambil keputusan.

## Fitur Utama
- **Web-based Interface**: Antarmuka mudah digunakan untuk memasukkan kondisi parameter lahan.
- **Fuzzy Inference System (Mamdani)**: Menggunakan himpunan fuzzy untuk mengevaluasi rule / aturan kesuburan tanah.
- **Defuzzifikasi Centroid (COG)**: Mengubah keluaran fuzzy rate menjadi nilai tegas (crisp) berbentuk dosis pupuk dalam kg/ha.

## Variabel Input
Sistem menggunakan 3 parameter input fuzzy:
1. **Kadar Nitrogen (mg/kg)**
   - Himpunan: Rendah (0-40), Sedang (25-75), Tinggi (60-100).
2. **pH Tanah**
   - Himpunan: Asam (4.0-6.5), Netral (5.5-7.5), Basa (7.0-9.0).
3. **Kelembaban Tanah (%)** 
   - Himpunan: Kering (0-50), Lembab (35-75), Basah (60-100).

## Variabel Output
Keluaran yang dihasilkan sistem adalah **Dosis Rekomendasi Pupuk (kg/ha)** yang dibagi dalam 5 kategori kebutuhan:
1. **Sangat Rendah** (< 75 kg/ha) - Tanah subur, pupuk minimal.
2. **Rendah** (75 - 134 kg/ha) - Tambahkan secukupnya.
3. **Sedang** (135 - 194 kg/ha) - Dosis standar anjuran.
4. **Tinggi** (195 - 254 kg/ha) - Intensif butuh unsur hara.
5. **Sangat Tinggi** (≥ 255 kg/ha) - Kondisi tanah kritis.

## Teknologi yang Digunakan
- **Backend:** Python + Framework Flask
- **Metode AI:** Fuzzy Logic Mamdani (diimplementasikan manual dengan fungsi *Membership*, *Rule Base Evaluator*, & *Defuzzifier*)
- **Frontend:** HTML, CSS, Vanilla JavaScript

## Cara Menjalankan Aplikasi
1. Aktifkan virtual environment (jika ada) dan install dependensi:
   ```bash
   pip install -r requirements.txt
   ```
2. Eksekusi program menggunakan Python:
   ```bash
   python app.py
   ```
3. Buka web browser Anda dan akses aplikasi di http://127.0.0.1:3000
