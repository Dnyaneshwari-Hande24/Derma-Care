from flask import Flask, request, render_template, redirect, url_for
import os
import numpy as np
import tensorflow as tf
from PIL import Image, ImageEnhance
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
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                top3_json TEXT
            )
        """)
        
        # Safe migration for existing users
        try:
            cursor.execute("ALTER TABLE predictions ADD COLUMN top3_json TEXT")
        except sqlite3.OperationalError:
            pass # Column already exists
            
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

def enhance_skin_image(img):
    """
    Apply a series of enhancements to make skin features more distinct.
    Boosts contrast and sharpness to help the model detect subtle patterns.
    """
    # 1. 1.3x Contrast Boost: Makes lesions pop against healthy skin
    enhancer = ImageEnhance.Contrast(img)
    img = enhancer.enhance(1.3)
    
    # 2. 1.5x Sharpness Boost: Defines borders of conditions like psoriasis or eczema
    enhancer = ImageEnhance.Sharpness(img)
    img = enhancer.enhance(1.5)
    
    # 3. 1.2x Color Boost: Enhances redness and pigmentation patterns
    enhancer = ImageEnhance.Color(img)
    img = enhancer.enhance(1.2)
    
    return img

# =========================
# 🔹 RECOMMENDATION SYSTEM
# =========================
def generate_skincare_routine(disease, skin_type):
    """
    Generate a personalized skincare routine based on AI diagnosis and user skin profile.
    """
    routine = {
        "recommendation": "Consult a dermatologist for an accurate diagnosis.",
        "precaution": "Avoid scratching or touching the affected area.",
        "routine": "Cleanse daily with a mild, fragrance-free wash.",
        "diet": "Drink plenty of water and eat antioxidant-rich foods."
    }
    
    # 1. Base Disease Logic
    if disease == "Acne":
        routine["recommendation"] = "Use salicylic acid or benzoyl peroxide treatments."
        routine["precaution"] = "Do not pop or pick at pimples to prevent scarring."
        routine["diet"] = "Avoid high-glycemic foods and dairy if they trigger breakouts."
    elif disease == "Eczema" or disease == "Atopic Dermatitis":
        routine["recommendation"] = "Apply thick emollients and barrier creams daily."
        routine["precaution"] = "Avoid hot showers, harsh soaps, and wool clothing."
        routine["diet"] = "Incorporate omega-3 fatty acids like salmon or walnuts."
    elif disease == "Psoriasis":
        routine["recommendation"] = "Use medicated creams containing coal tar or salicylic acid."
        routine["precaution"] = "Manage stress levels and avoid skin trauma (Koebner phenomenon)."
        routine["diet"] = "Consider an anti-inflammatory diet rich in vegetables."
    elif disease == "Melanoma" or disease == "Benign keratosis" or disease == "Melanocytic nevus":
        routine["recommendation"] = "Monitor closely using the ABCDE rule. Consult a doctor immediately for changes."
        routine["precaution"] = "Strict sun protection is mandatory. Avoid tanning beds entirely."
        routine["routine"] = "Apply Broad-Spectrum SPF 50+ sunscreen every 2 hours when outdoors."
        routine["diet"] = "Maintain a well-balanced diet to support immune health."
    elif disease == "redness":
        routine["recommendation"] = "Use soothing ingredients like niacinamide, centella asiatica, or green tea."
        routine["precaution"] = "Avoid physical exfoliants, alcohol-based toners, and extreme weather."
        routine["diet"] = "Avoid spicy foods, hot beverages, and alcohol which can trigger flushing."
    elif "Normal" in disease or disease == "Unknown_Normal":
        routine["recommendation"] = "Maintain your current healthy skin boundary."
        routine["precaution"] = "Always wear sunscreen to prevent premature aging and damage."
    
    # 2. Skin Type Modifiers
    if skin_type == "Oily":
        if disease == "Acne":
            routine["routine"] = "Double cleanse PM. Use a foaming cleanser and oil-free gel moisturizer."
            routine["precaution"] += " Choose strictly non-comedogenic makeup."
        else:
            routine["routine"] = "Use a lightweight, gel-based moisturizer and a balancing cleanser."
    elif skin_type == "Dry":
        if disease == "Eczema" or disease == "Atopic Dermatitis":
            routine["routine"] = "Use a cream-based hydrating cleanser. Apply an ointment immediately after bathing."
        else:
            routine["routine"] = "Use a hydrating milky cleanser and a ceramide-rich cream."
    elif skin_type == "Combination":
        routine["routine"] = "Use a gentle cleanser. Apply lighter gel on the T-zone, and richer cream on dry cheeks."
        
    return routine
# =========================
# 🔹 ROUTES
# =========================
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/predict", methods=["POST"])
def predict():
    skin_type = request.form.get("skin_type", "Normal")
    
    params = {
        "prediction": "Unknown",
        "confidence": 0,
        "risk": "N/A",
        "routine": {},
        "skin_type": skin_type,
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
        params["prediction"] = "Validation Error"
        params["recommendation"] = "This is not a skin image. Please upload a valid skin image."
        return render_template("result.html", **params)

    if model is None:
        params["prediction"] = "Model not initialized"
        params["recommendation"] = "Wait for model training to complete."
        return render_template("result.html", **params)

    try:
        # 🔹 SMART PREPROCESSING: Unconditional Auto Image Enhancement
        img = Image.open(filepath).convert("RGB")
        img = img.resize((IMG_SIZE, IMG_SIZE))
        
        # Auto-adjust Brightness and Contrast before prediction
        enhancer_brightness = ImageEnhance.Brightness(img)
        img = enhancer_brightness.enhance(1.1)  # 10% brightness boost
        
        enhancer_contrast = ImageEnhance.Contrast(img)
        img = enhancer_contrast.enhance(1.2)    # 20% contrast boost
        
        params["is_optimized"] = True # Notify UI that smart preprocessing was applied
        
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

        # 🔹 2. AUTO-OPTIMIZATION (If uncertain or Non-skin disease)
        # If the result is 'Non-skin disease' with moderate confidence, or any result is very low confidence,
        # we re-run with an enhanced image to uncover hidden features.
        should_optimize = (disease == "Non-skin disease" and conf < 0.60) or conf < 0.25
        
        if should_optimize:
            print("AI Optimizer triggered: Attempting enhancement...")
            try:
                # Enhance original image
                enhanced_img = enhance_skin_image(img) # 'img' is already opened as RGB
                
                # Preprocess for model again
                enhanced_arr = np.array(enhanced_img).astype('float32')
                enhanced_arr = tf.keras.applications.mobilenet_v2.preprocess_input(enhanced_arr)
                enhanced_arr = np.expand_dims(enhanced_arr, axis=0)
                
                # Predict again
                new_preds = model.predict(enhanced_arr)[0]
                new_top_indices = np.argsort(new_preds)[-3:][::-1]
                
                new_top3 = []
                for idx in new_top_indices:
                    new_top3.append({
                        "class": class_names[idx] if idx < len(class_names) else "Unknown",
                        "confidence": float(new_preds[idx])
                    })
                
                new_conf = new_top3[0]["confidence"]
                new_disease = new_top3[0]["class"]

                # We ONLY switch results if:
                # 1. New prediction is NOT 'Non-skin disease' OR
                # 2. Confidence significantly increased
                if (new_disease != "Non-skin disease" and new_conf > 0.15) or new_conf > (conf + 0.10):
                    print(f"Optimization successful: {disease} ({conf}) -> {new_disease} ({new_conf})")
                    params["prediction"] = new_disease
                    params["confidence"] = round(new_conf * 100, 2)
                    params["top_3"] = new_top3
                    params["is_optimized"] = True
                    # Update local refs for risk calculation
                    disease = new_disease
                    conf = new_conf
            except Exception as opt_e:
                print(f"Optimization failed: {opt_e}")

        # 🔹 3. Specialized Non-Skin Rejections
        if disease == "Non-skin disease" and conf > 0.40:
            params["is_rejected"] = True
            params["recommendation"] = "This is not recognized as a skin condition."
        elif disease == "Unknown_Normal" and conf < 0.40:
            params["is_uncertain"] = True
        elif conf < 0.05: # Rejection threshold for 34-classes
            params["is_rejected"] = True
            params["prediction"] = "Low Confidence"
            params["recommendation"] = "The AI is very uncertain about this image. Please ensure the photo is well-lit and in focus."
        elif conf < 0.25: # Show prediction but warn user
            params["is_uncertain"] = True

        if not params["is_rejected"]:
            # Set Risk
            if conf >= 0.80:
                params["risk"] = "High"
            elif conf >= 0.50:
                params["risk"] = "Medium"
            else:
                params["risk"] = "Low"
            
            params["routine"] = generate_skincare_routine(disease, skin_type)

            # 🔹 3. SAVE TO HISTORY (Success Only)
            try:
                conn = sqlite3.connect("dermacare.db")
                cursor = conn.cursor()
                # Insert includes top_3 as JSON string
                top3_json = json.dumps(params['top_3'])
                cursor.execute(
                    "INSERT INTO predictions (disease, confidence, risk, image_path, top3_json) VALUES (?, ?, ?, ?, ?)",
                    (disease, params['confidence'], params['risk'], filepath, top3_json)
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

@app.route("/progress")
def progress():
    try:
        track_disease = request.args.get('track', None)
        conn = sqlite3.connect("dermacare.db")
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # 1. Fetch ALL predictions to build timeline and get tracked records
        cursor.execute("SELECT * FROM predictions ORDER BY timestamp DESC")
        all_rows = cursor.fetchall()
        
        # Find all uniquely predicted diseases for the dropdown
        unique_diseases = list(set([row['disease'] for row in all_rows]))
        unique_diseases.sort()
        
        # Filter rows based on tracking choice
        rows = []
        if track_disease and track_disease != "all":
            for r in all_rows:
                # Include if primary disease matches OR if it's in the top3
                if r['disease'] == track_disease:
                    rows.append(r)
                elif r['top3_json']:
                    try:
                        top3_data = json.loads(r['top3_json'])
                        for t in top3_data:
                            if t['class'] == track_disease:
                                rows.append(r)
                                break
                    except:
                        pass
        else:
            rows = all_rows
        
        # 2. Logic for comparison: Compare the latest 2 filtered entries
        comparison = None
        if len(rows) >= 2:
            latest = rows[0]
            previous = rows[1]
            
            latest_conf = float(latest['confidence'])
            prev_conf = float(previous['confidence'])
            
            # If tracking a specific disease, override the confidence with the actual JSON confidence for that disease
            if track_disease and track_disease != "all":
                latest_conf = 0.0
                prev_conf = 0.0
                if latest['top3_json']:
                    try:
                        for item in json.loads(latest['top3_json']):
                            if item['class'] == track_disease:
                                latest_conf = round(item['confidence'] * 100, 2)
                    except: pass
                if previous['top3_json']:
                    try:
                        for item in json.loads(previous['top3_json']):
                            if item['class'] == track_disease:
                                prev_conf = round(item['confidence'] * 100, 2)
                    except: pass
            
            status = ""
            badge_class = ""
            diff = round(abs(latest_conf - prev_conf), 2)

            is_same = latest['disease'] == previous['disease']
            is_tracking = track_disease and track_disease != "all"
            
            # If they are explicitly testing the same condition, OR we are forcing a single condition via dropdown
            if is_same or is_tracking:
                if latest_conf < prev_conf:
                    status = "Improvement 📈"
                    badge_class = "success"
                elif latest_conf == prev_conf:
                    status = "No Change 😐"
                    badge_class = "secondary"
                else:
                    status = "Condition Worsening 📉"
                    badge_class = "danger"
            else:
                # Diagnosis Changed Logic
                status = "Diagnosis Changed 🔄"
                badge_class = "warning"
            
            comparison = {
                "latest": {
                    "disease": track_disease if is_tracking else latest['disease'],
                    "date": datetime.strptime(latest['timestamp'], '%Y-%m-%d %H:%M:%S').strftime('%b %d'),
                    "confidence": latest_conf,
                    "image_path": latest['image_path']
                },
                "previous": {
                    "disease": track_disease if is_tracking else previous['disease'],
                    "date": datetime.strptime(previous['timestamp'], '%Y-%m-%d %H:%M:%S').strftime('%b %d'),
                    "confidence": prev_conf,
                    "image_path": previous['image_path']
                },
                "status": status,
                "badge_class": badge_class,
                "diff": diff,
                "same_disease": is_same or is_tracking,
                "tracked_disease": track_disease
            }

        # Format timeline items
        timeline = []
        for row in rows:
            try:
                dt = datetime.strptime(row['timestamp'], '%Y-%m-%d %H:%M:%S')
                
                # If tracking, override the displayed confidence in the timeline as well
                disp_conf = float(row['confidence'])
                disp_disease = row['disease']
                if track_disease and track_disease != "all":
                    disp_disease = track_disease
                    disp_conf = 0.0
                    if row['top3_json']:
                        try:
                            for item in json.loads(row['top3_json']):
                                if item['class'] == track_disease:
                                    disp_conf = round(item['confidence'] * 100, 2)
                        except: pass
                
                timeline.append({
                    "date": dt.strftime('%b %d, %Y'),
                    "time": dt.strftime('%I:%M %p'),
                    "disease": disp_disease,
                    "confidence": disp_conf,
                    "image_path": row['image_path'] if row['image_path'] else "static/img/placeholder.png"
                })
            except:
                continue
                
        conn.close()
        return render_template("progress.html", timeline=timeline, comparison=comparison, unique_diseases=unique_diseases, track_disease=track_disease)
    except Exception as e:
        print(f"Progress fetch error: {e}")
        return render_template("progress.html", timeline=[], comparison=None, unique_diseases=[], track_disease=None)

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
    app.run(host="0.0.0.0", port=10000)