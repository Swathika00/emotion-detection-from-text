# Text Emotion Analysis

A Flask-based web application that uses Deep Learning (LSTM neural network) to analyze emotions in text. The model can classify text into 5 emotion categories: Neutral, Happy, Sad, Love and Anger.

## Features

- 🎭 Real-time emotion detection from text input
- 📊 Confidence scores and probability distribution for all emotions
- 🌐 Clean and responsive web interface
- 🔥 Deep Learning model (LSTM) for accurate predictions
- 👌 Multi-Class Emotion Classification

## Quick Start

### Prerequisites

- Python 3.8+
- TensorFlow 2.x

### Installation

1. Install dependencies:
```
bash
pip install -r requirements.txt
```

2. Run the application:
```
bash
python app.py
```

3. Open your browser and navigate to:
```
http://127.0.0.1:5001
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Main web interface |
| `/predict` | POST | Predict emotion from text |
| `/health` | GET | Health check endpoint |

### Prediction API Example

```
bash
curl -X POST http://127.0.0.1:5001/predict \
  -H "Content-Type: application/json" \
  -d '{"text": "I am so happy today!"}'
```

Response:
```
json
{
  "success": true,
  "emotion": "Happy",
  "confidence": 46.93,
  "probabilities": {
    "Anger": 0.007,
    "Happy": 0.469,
    "Love": 0.134,
    "Neutral": 0.208,
    "Sad": 0.178
  },
  "text": "I am so happy today!"
}
```

## Project Structure

```
Text-Emotion-Analysis-master/
├── app.py              # Main Flask application
├── model.h5            # Trained LSTM model
├── tokenizer.pickle   # Fitted tokenizer
├── requirements.txt    # Python dependencies
└── static/             # Frontend files
    ├── index.html
    ├── script.js
    └── styles.css
```

## Technologies Used

- **Backend**: Flask, Flask-CORS
- **ML/DL**: TensorFlow, Keras, NumPy
- **Frontend**: HTML, CSS, JavaScript

## License

MIT
