from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import numpy as np
import pickle
import os

# Try TensorFlow 2.x imports first, fall back to Keras if needed
try:
    from tensorflow.keras.models import load_model
    from tensorflow.keras.preprocessing.text import Tokenizer
    from tensorflow.keras.preprocessing.sequence import pad_sequences
except ImportError:
    try:
        from keras.models import load_model
        from keras.preprocessing.text import Tokenizer
        from keras.preprocessing.sequence import pad_sequences
    except ImportError:
        # For newer TensorFlow versions, use tf.keras
        import tensorflow as tf
        from tensorflow import keras
        load_model = keras.models.load_model
        Tokenizer = keras.preprocessing.text.Tokenizer
        pad_sequences = keras.preprocessing.sequence.pad_sequences

app = Flask(__name__, static_folder='static')
CORS(app)

# Constants
MAX_SEQUENCE_LENGTH = 30
CLASSES = ["Neutral", "Happy", "Sad", "Love", "Anger"]

# Global variables for model and tokenizer
model = None
tokenizer = None

def load_model_and_tokenizer():
    """Load the trained model and tokenizer"""
    global model, tokenizer
    
    try:
        # Try to load the model (check for different possible filenames)
        model_paths = [
            'checkpoint-0.6480.h5',
            'BalanceNet.h5',
            'model.h5'
        ]
        
        model_loaded = False
        for model_path in model_paths:
            if os.path.exists(model_path):
                print(f"Loading model from {model_path}...")
                model = load_model(model_path)
                model_loaded = True
                break
        
        if not model_loaded:
            print("Warning: Model file not found. Please train the model first.")
            return False
        
        # Load tokenizer
        if os.path.exists('tokenizer.pickle'):
            print("Loading tokenizer...")
            with open('tokenizer.pickle', 'rb') as handle:
                tokenizer = pickle.load(handle)
            print("Model and tokenizer loaded successfully!")
            return True
        else:
            print("Warning: tokenizer.pickle not found.")
            return False
            
    except Exception as e:
        print(f"Error loading model/tokenizer: {str(e)}")
        return False

def predict_emotion(text):
    """Predict emotion from text"""
    if model is None or tokenizer is None:
        return None, "Model not loaded. Please train the model first."
    
    try:
        # Convert text to sequence
        sequences = tokenizer.texts_to_sequences([text])
        
        # Pad sequences
        data_int = pad_sequences(sequences, padding='pre', maxlen=(MAX_SEQUENCE_LENGTH-5))
        data = pad_sequences(data_int, padding='post', maxlen=MAX_SEQUENCE_LENGTH)
        
        # Predict
        y_prob = model.predict(data, verbose=0)
        pred_index = np.argmax(y_prob[0])
        emotion = CLASSES[pred_index]
        confidence = float(y_prob[0][pred_index])
        
        # Get all probabilities
        probabilities = {
            CLASSES[i]: float(y_prob[0][i]) for i in range(len(CLASSES))
        }
        
        return emotion, confidence, probabilities
        
    except Exception as e:
        return None, f"Error during prediction: {str(e)}"

@app.route('/')
def index():
    """Serve the main HTML page"""
    return send_from_directory('static', 'index.html')

@app.route('/predict', methods=['POST'])
def predict():
    """API endpoint for emotion prediction"""
    try:
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({
                'error': 'Please provide text in the request body',
                'success': False
            }), 400
        
        text = data['text'].strip()
        
        if not text:
            return jsonify({
                'error': 'Text cannot be empty',
                'success': False
            }), 400
        
        # Predict emotion
        result = predict_emotion(text)
        
        if result[0] is None:
            return jsonify({
                'error': result[1],
                'success': False
            }), 500
        
        emotion, confidence, probabilities = result
        
        return jsonify({
            'success': True,
            'emotion': emotion,
            'confidence': round(confidence * 100, 2),
            'probabilities': probabilities,
            'text': text
        })
        
    except Exception as e:
        return jsonify({
            'error': f'Server error: {str(e)}',
            'success': False
        }), 500

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    model_status = model is not None
    tokenizer_status = tokenizer is not None
    
    return jsonify({
        'status': 'healthy' if (model_status and tokenizer_status) else 'degraded',
        'model_loaded': model_status,
        'tokenizer_loaded': tokenizer_status
    })

if __name__ == '__main__':
    print("Initializing Emotion Analysis API...")
    try:
        load_model_and_tokenizer()
    except Exception as e:
        print(f"Warning during initialization: {e}")
        print("Server will start but predictions may not work until model is loaded.")
    
    # Use PORT environment variable if available (for deployment)
    port = int(os.environ.get('PORT', 5001))
    host = os.environ.get('HOST', '127.0.0.1')
    debug = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'
    
    print(f"Starting Flask server on http://{host}:{port}")
    print("Open your browser and navigate to: http://{}:{}".format(host, port))
    try:
        app.run(debug=debug, host=host, port=port, use_reloader=False)
    except Exception as e:
        print(f"Error starting server: {e}")
        print("Trying alternative port {}...".format(port + 1))
        app.run(debug=debug, host=host, port=port + 1, use_reloader=False)

