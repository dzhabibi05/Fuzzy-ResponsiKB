from flask import Flask, render_template, request, jsonify
import math

app = Flask(__name__)

# Membership Functions

def trimf(x, a, b, c):
    """Triangular membership function"""
    if x <= a or x >= c:
        return 0.0
    elif a < x <= b:
        return (x - a) / (b - a)
    else:
        return (c - x) / (c - b)

def trapmf(x, a, b, c, d):
    """Trapezoidal membership function"""
    if x <= a or x >= d:
        return 0.0
    elif a < x <= b:
        return (x - a) / (b - a)
    elif b < x <= c:
        return 1.0
    else:
        return (d - x) / (d - c)

# Fuzzifikasi

def fuzzify_nitrogen(n):
    """Kadar Nitrogen (mg/kg): 0-100"""
    return {
        "rendah":  trapmf(n, 0, 0, 20, 40),
        "sedang":  trimf(n, 25, 50, 75),
        "tinggi":  trapmf(n, 60, 80, 100, 100),
    }

def fuzzify_ph(ph):
    """pH Tanah: 4.0 - 9.0"""
    return {
        "asam":    trapmf(ph, 4.0, 4.0, 5.5, 6.5),
        "netral":  trimf(ph, 5.5, 6.8, 7.5),
        "basa":    trapmf(ph, 7.0, 7.5, 9.0, 9.0),
    }

def fuzzify_kelembaban(k):
    """Kelembaban Tanah (%): 0-100"""
    return {
        "kering":  trapmf(k, 0, 0, 30, 50),
        "lembab":  trimf(k, 35, 55, 75),
        "basah":   trapmf(k, 60, 80, 100, 100),
    }

# Rule Base (Mamdani)

def evaluate_rules(n_mf, ph_mf, k_mf):
    """
    Output dosis pupuk (kg/ha): sangat_rendah, rendah, sedang, tinggi, sangat_tinggi
    Range output: 0 - 300 kg/ha
    """
    rules = []

    # Nitrogen rendah → butuh pupuk lebih banyak
    rules.append(("sangat_tinggi", min(n_mf["rendah"], ph_mf["asam"],  k_mf["kering"])))
    rules.append(("sangat_tinggi", min(n_mf["rendah"], ph_mf["asam"],  k_mf["lembab"])))
    rules.append(("tinggi", min(n_mf["rendah"], ph_mf["asam"],  k_mf["basah"])))
    rules.append(("tinggi", min(n_mf["rendah"], ph_mf["netral"],k_mf["kering"])))
    rules.append(("tinggi", min(n_mf["rendah"], ph_mf["netral"],k_mf["lembab"])))
    rules.append(("sedang", min(n_mf["rendah"], ph_mf["netral"],k_mf["basah"])))
    rules.append(("tinggi", min(n_mf["rendah"], ph_mf["basa"],  k_mf["kering"])))
    rules.append(("sedang", min(n_mf["rendah"], ph_mf["basa"],  k_mf["lembab"])))
    rules.append(("sedang", min(n_mf["rendah"], ph_mf["basa"],  k_mf["basah"])))

    # Nitrogen sedang → dosis moderat
    rules.append(("tinggi", min(n_mf["sedang"], ph_mf["asam"],  k_mf["kering"])))
    rules.append(("sedang", min(n_mf["sedang"], ph_mf["asam"],  k_mf["lembab"])))
    rules.append(("rendah", min(n_mf["sedang"], ph_mf["asam"],  k_mf["basah"])))
    rules.append(("sedang", min(n_mf["sedang"], ph_mf["netral"],k_mf["kering"])))
    rules.append(("rendah", min(n_mf["sedang"], ph_mf["netral"],k_mf["lembab"])))
    rules.append(("rendah", min(n_mf["sedang"], ph_mf["netral"],k_mf["basah"])))
    rules.append(("sedang", min(n_mf["sedang"], ph_mf["basa"],  k_mf["kering"])))
    rules.append(("rendah", min(n_mf["sedang"], ph_mf["basa"],  k_mf["lembab"])))
    rules.append(("sangat_rendah", min(n_mf["sedang"], ph_mf["basa"],  k_mf["basah"])))

    # Nitrogen tinggi → butuh pupuk sedikit
    rules.append(("sedang", min(n_mf["tinggi"], ph_mf["asam"],  k_mf["kering"])))
    rules.append(("rendah", min(n_mf["tinggi"], ph_mf["asam"],  k_mf["lembab"])))
    rules.append(("sangat_rendah", min(n_mf["tinggi"], ph_mf["asam"],  k_mf["basah"])))
    rules.append(("rendah", min(n_mf["tinggi"], ph_mf["netral"],k_mf["kering"])))
    rules.append(("sangat_rendah", min(n_mf["tinggi"], ph_mf["netral"],k_mf["lembab"])))
    rules.append(("sangat_rendah", min(n_mf["tinggi"], ph_mf["netral"],k_mf["basah"])))
    rules.append(("rendah", min(n_mf["tinggi"], ph_mf["basa"],  k_mf["kering"])))
    rules.append(("sangat_rendah", min(n_mf["tinggi"], ph_mf["basa"],  k_mf["lembab"])))
    rules.append(("sangat_rendah", min(n_mf["tinggi"], ph_mf["basa"],  k_mf["basah"])))

    # Agregasi: ambil max per output class
    output_mf = {
        "sangat_rendah": 0.0,
        "rendah":        0.0,
        "sedang":        0.0,
        "tinggi":        0.0,
        "sangat_tinggi": 0.0,
    }
    for label, strength in rules:
        output_mf[label] = max(output_mf[label], strength)

    return output_mf

# Defuzzifikasi (Centroid)

def defuzzify(output_mf):
    """Centroid method, output range 0-300 kg/ha"""
    # Output membership functions centers
    centers = {
        "sangat_rendah": 30,
        "rendah":        90,
        "sedang":        150,
        "tinggi":        210,
        "sangat_tinggi": 270,
    }

    numerator   = sum(output_mf[k] * centers[k] for k in centers)
    denominator = sum(output_mf[k] for k in centers)

    if denominator == 0:
        return 0.0
    return round(numerator / denominator, 2)

# Routes

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/hitung", methods=["POST"])
def hitung():
    data = request.get_json()
    nitrogen    = float(data.get("nitrogen", 50))
    ph          = float(data.get("ph", 6.5))
    kelembaban  = float(data.get("kelembaban", 50))

    # Fuzzifikasi
    n_mf  = fuzzify_nitrogen(nitrogen)
    ph_mf = fuzzify_ph(ph)
    k_mf  = fuzzify_kelembaban(kelembaban)

    # Inferensi
    output_mf = evaluate_rules(n_mf, ph_mf, k_mf)

    # Defuzzifikasi
    dosis = defuzzify(output_mf)

    # Kategori dosis
    if dosis < 75:
        kategori = "Sangat Rendah"
        warna = "#4ade80"
        saran = "Tanah sudah subur. Pemberian pupuk minimal sudah cukup."
    elif dosis < 135:
        kategori = "Rendah"
        warna = "#86efac"
        saran = "Tambahkan pupuk secukupnya. Pantau perkembangan tanaman."
    elif dosis < 195:
        kategori = "Sedang"
        warna = "#fbbf24"
        saran = "Berikan pupuk sesuai anjuran. Perhatikan kondisi cuaca."
    elif dosis < 255:
        kategori = "Tinggi"
        warna = "#f97316"
        saran = "Tanah kekurangan unsur hara. Pemupukan intensif diperlukan."
    else:
        kategori = "Sangat Tinggi"
        warna = "#ef4444"
        saran = "Kondisi tanah kritis. Segera lakukan pemupukan dan perbaikan lahan."

    return jsonify({
        "dosis": dosis,
        "kategori": kategori,
        "warna": warna,
        "saran": saran,
        "membership": {
            "nitrogen": n_mf,
            "ph": ph_mf,
            "kelembaban": k_mf,
            "output": output_mf,
        }
    })

if __name__ == "__main__":
    app.run(debug=True, port=3000)
