from flask import Flask, request, jsonify
from flask_cors import CORS
import numpy as np
from PIL import Image
import base64
import io

app = Flask(__name__)
CORS(app)

# Load model weights
weights = np.load('mnist_model_weights.npz')
w_layer1 = weights['w_layer1']
bias_layer1 = weights['bias_layer1']
w_layer2 = weights['w_layer2']
bias_layer2 = weights['bias_layer2']
w_output = weights['w_output']
bias_output = weights['bias_output']

def preprocess_image(image_base64):
    """
    Preprocess the image from base64 to the format expected by the model.
    - Decode base64
    - Convert to grayscale
    - Invert colors (white background to black, black digit to white)
    - Resize to 28x28
    - Normalize to [0, 1]
    - Flatten to 784-dim vector
    """
    # Decode base64 image
    image_data = base64.b64decode(image_base64)
    image = Image.open(io.BytesIO(image_data))

    # Convert to grayscale
    image = image.convert('L')

    # Resize to 28x28
    image = image.resize((28, 28), Image.Resampling.LANCZOS)

    # Convert to numpy array
    image_array = np.array(image)

    # Invert colors: our model expects white digits on black background
    # Canvas gives us black digits on white background
    image_array = 255 - image_array

    # Normalize to [0, 1]
    image_array = image_array / 255.0

    # Flatten to 784-dim vector
    image_flat = image_array.reshape(1, 784)

    return image_flat

def predict(image_vector):
    """
    Forward pass through the neural network.
    Returns probabilities for each digit (0-9).
    """
    # Layer 1
    z1 = image_vector @ w_layer1.T + bias_layer1
    h1 = np.maximum(z1, 0)  # ReLU activation

    # Layer 2
    z2 = h1 @ w_layer2.T + bias_layer2
    h2 = np.maximum(z2, 0)  # ReLU activation

    # Output layer
    z3 = h2 @ w_output.T + bias_output

    # Softmax
    exp_scores = np.exp(z3 - np.max(z3, axis=1, keepdims=True))
    probabilities = exp_scores / np.sum(exp_scores, axis=1, keepdims=True)

    return probabilities[0]

@app.route('/')
def home():
    return jsonify({
        'status': 'MNIST Digit Classifier API is running',
        'endpoint': '/predict',
        'method': 'POST'
    })

@app.route('/predict', methods=['POST'])
def predict_digit():
    try:
        data = request.get_json()

        if 'image' not in data:
            return jsonify({'error': 'No image provided'}), 400

        # Preprocess image
        image_vector = preprocess_image(data['image'])

        # Make prediction
        probabilities = predict(image_vector)

        # Get predicted digit
        predicted_digit = int(np.argmax(probabilities))

        # Get top 3 predictions
        top3_indices = np.argsort(probabilities)[-3:][::-1]
        top3 = [
            {
                'digit': int(idx),
                'confidence': float(probabilities[idx])
            }
            for idx in top3_indices
        ]

        # Return response
        return jsonify({
            'digit': predicted_digit,
            'probabilities': probabilities.tolist(),
            'top3': top3
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=7860)
