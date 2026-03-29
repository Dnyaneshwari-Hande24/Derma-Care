from flask import Flask, request, render_template, redirect, url_for
import os
import numpy as np
import tensorflow as tf
from PIL import Image
import sqlite3
import json
from datetime import datetime

# =========================
# 🔹 INIT APP
# =========================
app = Flask(__name__)

UPLOAD_FOLDER = "static/uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

IMG_SIZE = 224

# =========================
# 🔹 LOAD MODEL
# =========================
def load_trained_model():
    """
    Load the best available model.
    Prioritizes 'best_skin_model.h5' (from fine-tuning) 
    over 'skin_disease_model.h5' (base training).
    """
    model_files = ["best_skin_model.h5", "skin_disease_model.h5"]
    for model_file in model_files:
        if os.path.exists(model_file):
            try:
                print(f"Loading preferred model: {model_file}")
                return tf.keras.models.load_model(model_file), "Optimized 'Best' Model" if "best" in model_file else "Standard Model"
            except Exception as e:
                print(f"Error loading {model_file}: {str(e)}")
    print("Warning: No model file found. Predictions will be disabled.")
    return None, "No Model Loaded"

model, active_model_name = load_trained_model()

# =========================
# 🔹 LOAD CLASS NAMES
# =========================
def load_class_names():
    try:
        if os.path.exists("class_names.json"):
            with open("class_names.json") as f:
                class_dict = json.load(f)
            # Ensure correct index mapping
            sorted_classes = sorted(class_dict.items(), key=lambda x: x[1])
            return [c[0] for c in sorted_classes]
        return []
    except:
        return []

class_names = load_class_names()

# =========================
# 🔹 DATABASE SETUP
# =========================
def init_db():
    try:
        conn = sqlite3.connect("dermacare.db")
        cursor = conn.cursor()
        # Updated table to store more UX-relevant data
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                disease TEXT,
                confidence REAL,
                risk TEXT,
                image_path TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"DB Error: {e}")

init_db()

# =========================
# 🔹 SKIN HEURISTIC CHECK
# =========================
def is_likely_skin(img_path):
    """
    Check if an image likely contains human skin pixels.
    Uses basic RGB heuristics to reject non-skin images (like parrots or objects).
    """
    try:
        img = Image.open(img_path).convert("RGB")
        img = img.resize((100, 100)) # Small size for speed
        arr = np.array(img).astype(np.float32)
        
        r, g, b = arr[:,:,0], arr[:,:,1], arr[:,:,2]
        
        # Human skin logic: R > G, R > B, High contrast between R and G
        # Works across different human skin tones
        mask = np.logical_and.reduce([
            r > 95, g > 40, b > 20,
            r > g, r > b,
            np.abs(r - g) > 15,
            (np.max(arr, axis=2) - np.min(arr, axis=2)) > 15
        ])
        
        # Loosened logic: Just checks for a dominant red/flesh tone presence
        skin_ratio = np.sum(mask) / (arr.shape[0] * arr.shape[1])
        return skin_ratio > 0.08 # Only 8% skin-like pixels needed now
    except:
        return True # Default to True if processing fails

# =========================
# 🔹 RECOMMENDATION SYSTEM
# =========================
def get_recommendation(disease):
    recommendations = {
        "Acne": "Use salicylic acid face wash and avoid oily food.",
        "Eczema": "Keep skin moisturized and avoid harsh soaps.",
        "Psoriasis": "Use medicated creams and manage stress.",
        "Melanoma": "Consult a dermatologist immediately.",
        "Atopic Dermatitis": "Use calming skincare and schedule follow-up care.",
        "Benign keratosis": "Monitor the area and seek evaluation if changes appear.",
        "Melanocytic nevus": "Track any changes and consult your dermatologist regularly."
    }
    return recommendations.get(disease, "Maintain healthy skincare routine and consult a doctor if needed.")

# =========================
# 🔹 ROUTES
# =========================
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/predict", methods=["POST"])
def predict():
    params = {
        "prediction": "Unknown",
        "confidence": 0,
        "risk": "N/A",
        "recommendation": "",
        "image_path": None,
        "is_rejected": False,
        "is_uncertain": False,
        "top_3": [],
        "active_model": active_model_name
    }

    if "image" not in request.files:
        params["prediction"] = "No file uploaded."
        return render_template("result.html", **params)

    file = request.files["image"]
    if file.filename == "":
        params["prediction"] = "No file selected."
        return render_template("result.html", **params)

    filepath = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(filepath)
    params["image_path"] = filepath

    # 🔹 1. Heuristic Skin Check (The 'Parrot' Filter)
    if not is_likely_skin(filepath):
        params["is_rejected"] = True
        params["prediction"] = "Not a Skin Disease"
        params["recommendation"] = "This image does not contain identifiable skin features. Please upload a clear photo of the affected area."
        return render_template("result.html", **params)

    if model is None:
        params["prediction"] = "Model not initialized"
        params["recommendation"] = "Wait for model training to complete."
        return render_template("result.html", **params)

    try:
        # Preprocess
        img = Image.open(filepath).convert("RGB")
        img = img.resize((IMG_SIZE, IMG_SIZE))
        img_array = np.array(img).astype('float32')
        img_array = tf.keras.applications.mobilenet_v2.preprocess_input(img_array)
        img_array = np.expand_dims(img_array, axis=0)

        # Predict
        preds = model.predict(img_array)[0]
        top_indices = np.argsort(preds)[-3:][::-1]
        
        top3 = []
        for idx in top_indices:
            top3.append({
                "class": class_names[idx] if idx < len(class_names) else "Unknown",
                "confidence": float(preds[idx])
            })

        conf = top3[0]["confidence"]
        disease = top3[0]["class"]

        params["prediction"] = disease
        params["confidence"] = round(conf * 100, 2)
        params["top_3"] = top3

        # 🔹 2. Specialized Non-Skin Rejections
        if disease == "Non-skin disease" and conf > 0.40:
            params["is_rejected"] = True
            params["recommendation"] = "This is not recognized as a skin condition."
        elif disease == "Unknown_Normal" and conf < 0.40:
            params["is_uncertain"] = True
        elif conf < 0.15: # Lowered from 0.25 to 0.15 for early training stages
            params["is_rejected"] = True
            params["recommendation"] = "The AI is uncertain about this image. Please ensure the photo is well-lit and in focus."

        if not params["is_rejected"]:
            # Set Risk
            if conf >= 0.80:
                params["risk"] = "High"
            elif conf >= 0.50:
                params["risk"] = "Medium"
            else:
                params["risk"] = "Low"
            
            params["recommendation"] = get_recommendation(disease)

            # 🔹 3. SAVE TO HISTORY (Success Only)
            try:
                conn = sqlite3.connect("dermacare.db")
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO predictions (disease, confidence, risk, image_path) VALUES (?, ?, ?, ?)",
                    (disease, params['confidence'], params['risk'], filepath)
                )
                conn.commit()
                conn.close()
            except Exception as e:
                print(f"Insert Error: {e}")

        return render_template("result.html", **params)

    except Exception as e:
        params["prediction"] = "System Error"
        params["recommendation"] = str(e)
        return render_template("result.html", **params)

@app.route("/history")
def history():
    try:
        conn = sqlite3.connect("dermacare.db")
        conn.row_factory = sqlite3.Row # Allows dictionary-like access
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM predictions ORDER BY timestamp DESC LIMIT 100")
        rows = cursor.fetchall()
        conn.close()

        # Format items for history.html
        history_items = []
        for row in rows:
            try:
                dt = datetime.strptime(row['timestamp'], '%Y-%m-%d %H:%M:%S')
                history_items.append({
                    "date": dt.strftime('%b %d, %Y'),
                    "time": dt.strftime('%I:%M %p'),
                    "disease": row['disease'],
                    "confidence": row['confidence'],
                    "risk": row['risk'],
                    "image_path": row['image_path'] if row['image_path'] else "static/img/placeholder.png"
                })
            except:
                continue

        return render_template("history.html", history_items=history_items)
    except Exception as e:
        print(f"History fetch error: {e}")
        return render_template("history.html", history_items=[])

@app.route("/clear_history", methods=["POST"])
def clear_history():
    try:
        conn = sqlite3.connect("dermacare.db")
        cursor = conn.cursor()
        cursor.execute("DELETE FROM predictions")
        conn.commit()
        conn.close()
    except:
        pass
    return redirect(url_for('history'))

if __name__ == "__main__":
    app.run(debug=True)