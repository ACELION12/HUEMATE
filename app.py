from flask import Flask, request, jsonify, render_template
from werkzeug.utils import secure_filename
import os
import cv2
import numpy as np
import tensorflow as tf

app = Flask(__name__)

# Ensure required folders exist
UPLOAD_FOLDER = 'uploads'
TEMPLATES_FOLDER = 'templates'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(TEMPLATES_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Load the trained TensorFlow model
model_path = r"C:/Users/pc/OneDrive/Desktop/refined project/New folder/skin_tone_modedl1.h5"
model = None
try:
    model = tf.keras.models.load_model(model_path)
    print("✅ Model loaded successfully.")
except Exception as e:
    print(f"❌ Error loading model: {e}")

# Define class labels
class_labels = [
    "Very Fair", "Fair", "Light", "Light Medium", "Medium", "Tan", "Medium Tan", "Deep Tan",
    "Deep", "Dark", "Very Dark", "Ebony", "Porcelain", "Beige", "Olive", "Honey",
    "Caramel", "Mocha", "Espresso"
]

# Define undertones
skin_tone_data = {
    "Very Fair": "Cool", "Fair": "Cool", "Light": "Neutral", "Light Medium": "Neutral",
    "Medium": "Warm", "Tan": "Warm", "Medium Tan": "Warm", "Deep Tan": "Warm",
    "Deep": "Neutral", "Dark": "Neutral", "Very Dark": "Warm", "Ebony": "Warm",
    "Porcelain": "Cool", "Beige": "Neutral", "Olive": "Neutral", "Honey": "Warm",
    "Caramel": "Warm", "Mocha": "Warm", "Espresso": "Warm"
}

# Recommended colors for each skin tone
color_mapping = {
    "Very Fair": ["#FFD1DC", "#ADD8E6", "#E6E6FA", "#FFFFF0", "#C0C0C0"],
    "Fair": ["#4682B4", "#50C878", "#D3D3D3", "#FFB6C1"],
    "Light": ["#F5F5DC", "#000080", "#FFDAB9", "#556B2F"],
    "Light Medium": ["#00008B", "#008080", "#FFD700", "#FF007F"],
    "Medium": ["#E2725B", "#FF4500", "#FFD700", "#808000"],
    "Tan": ["#CC5500", "#40E0D0", "#FF6F61", "#8B4513"],
    "Medium Tan": ["#556B2F", "#B7410E", "#DAA520"],
    "Deep Tan": ["#800020", "#8B4513", "#7D26CD"],
    "Deep": ["#008080", "#8E4585", "#D2B48C", "#228B22"],
    "Dark": ["#8B0000", "#0047AB", "#C19A6B", "#DAA520"],
    "Very Dark": ["#800080", "#9B111E", "#006400", "#8B4513"],
    "Ebony": ["#FFFFFF", "#FF4500", "#4169E1"],
    "Porcelain": ["#FFB6C1", "#E6E6FA", "#87CEEB"],
    "Beige": ["#FF7F50", "#98FB98", "#FFFFF0", "#A0522D"],
    "Olive": ["#556B2F", "#800020", "#FFD700"],
    "Honey": ["#FF8C00", "#FFBF00", "#000080"],
    "Caramel": ["#D2B48C", "#9370DB", "#006400"],
    "Mocha": ["#722F37", "#B87333", "#FFD700"],
    "Espresso": ["#191970", "#E97451", "#8B4513"]
}


def preprocess_image(image_path, target_size):
    image = cv2.imread(image_path)
    if image is None:
        return None, {"error": "Invalid image file"}
    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    image = cv2.resize(image, target_size)
    image = image / 255.0
    return np.expand_dims(image, axis=0), None


import signal

class TimeoutException(Exception):
    pass

def timeout_handler(signum, frame):
    raise TimeoutException

def detect_skin_tone(image_path):
    signal.signal(signal.SIGALRM, timeout_handler)
    signal.alarm(30)  # Set a 30-second timeout

    try:
        if model is None:
            return {"error": "Model not loaded"}

        target_size = (model.input_shape[1], model.input_shape[2])
        image, error = preprocess_image(image_path, target_size)
        if error:
            return error

        prediction = model.predict(image)[0]
        predicted_class = np.argmax(prediction)
        confidence_score = np.max(prediction)

        all_predictions = {
            class_labels[i]: float(prediction[i]) for i in range(len(class_labels))
        }

        sorted_predictions = sorted(
            all_predictions.items(), key=lambda item: item[1], reverse=True
        )

        detected_tone = class_labels[predicted_class]
        undertone = skin_tone_data.get(detected_tone, "Unknown")
        recommended_colors = color_mapping.get(detected_tone, ["#808080"])

        return {
            "skin_tone": detected_tone,
            "undertone": undertone,
            "confidence": float(confidence_score),
            "recommended_colors": recommended_colors,
            "evaluation_metrics": sorted_predictions
        }
    except TimeoutException:
        return {"error": "Prediction timed out. The model took too long to respond."}
    except Exception as e:
        return {"error": f"An unexpected error occurred: {e}"}
    finally:
        signal.alarm(0)  # Disable the alarm


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/analyze', methods=['POST'])
def analyze():
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400

    filename = secure_filename(file.filename)
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(file_path)

    result = detect_skin_tone(file_path)
    os.remove(file_path)
    return jsonify(result)


if __name__ == '__main__':
    print("✅ Flask application is running...")
    app.run(debug=True)
