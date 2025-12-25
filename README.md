# MNIST Digit Recognition Web App

A real-time handwritten digit classifier with brutalist design, deployed on Vercel (frontend) and Hugging Face Spaces (backend).

## Features

- **Drawing Canvas**: 400×400px canvas with touch and mouse support
- **Real-time Predictions**: Debounced inference (300ms) as you draw
- **Brutalist Design**: Georgia serif typography, thick borders, soft color palette
- **Training Code Viewer**: Expandable section showing the complete training code

## Design System

- **Typography**: Georgia serif throughout, 700-900 weight headings
- **Colors**:
  - Background: `#F5F1E8` (warm cream)
  - Text: `#2B2B2B` (soft charcoal)
  - Accent: `#A67C52` (muted terracotta)
- **Layout**: Single column, max-width 680px, thick 6-8px borders

## Tech Stack

### Frontend
- Static HTML/CSS/JavaScript
- Vanilla JavaScript (no frameworks)
- Deployed on Vercel

### Backend
- Flask API on Hugging Face Spaces
- NumPy for inference
- PIL for image preprocessing
- Docker containerized

## Project Structure

```
mnist_interactive/
├── index.html              # Frontend UI
├── style.css               # Brutalist styling
├── script.js               # Canvas drawing & API calls
├── app.py                  # Flask API backend
├── requirements.txt        # Python dependencies
├── Dockerfile              # HF Spaces container
├── vercel.json            # Vercel deployment config
├── mnist_model_weights.npz # Trained model weights (REQUIRED - see below)
└── mnist_attempt1.py      # Training code reference
```

## Deployment Instructions

### IMPORTANT: Generate Model Weights First

The model weights file (`mnist_model_weights.npz`) is required but not included. You must generate it by running the training code:

```bash
# Install TensorFlow (needed only for training)
pip install tensorflow numpy

# Run the training script
python mnist_attempt1.py

# This will create mnist_model_weights.npz in the current directory
```

The training takes approximately 30-60 minutes and achieves ~97% accuracy on MNIST.

### Step 1: Deploy Backend to Hugging Face Spaces

1. Create a new Space on [Hugging Face](https://huggingface.co/spaces)
   - Select **Docker** as the Space type
   - Choose **Public** visibility (free tier)

2. Clone the Space repository:
   ```bash
   git clone https://huggingface.co/spaces/YOUR_USERNAME/YOUR_SPACE_NAME
   cd YOUR_SPACE_NAME
   ```

3. Copy backend files to the Space:
   ```bash
   cp app.py YOUR_SPACE_NAME/
   cp requirements.txt YOUR_SPACE_NAME/
   cp Dockerfile YOUR_SPACE_NAME/
   cp mnist_model_weights.npz YOUR_SPACE_NAME/
   ```

4. Push to Hugging Face:
   ```bash
   git add .
   git commit -m "Initial deployment"
   git push
   ```

5. Note your Space URL: `https://YOUR_USERNAME-YOUR_SPACE_NAME.hf.space`

### Step 2: Configure Frontend API Endpoint

1. Open `script.js`
2. Update the API endpoint on line 2:
   ```javascript
   const API_ENDPOINT = 'https://YOUR_USERNAME-YOUR_SPACE_NAME.hf.space/predict';
   ```

### Step 3: Deploy Frontend to Vercel

1. Install Vercel CLI (if not already installed):
   ```bash
   npm install -g vercel
   ```

2. Deploy from the project directory:
   ```bash
   cd mnist_interactive
   vercel
   ```

3. Follow the prompts:
   - Set up and deploy? **Y**
   - Which scope? Select your account
   - Link to existing project? **N**
   - Project name? **mnist-interactive** (or your choice)
   - In which directory is your code located? **./**
   - Want to override settings? **N**

4. Your frontend will be live at the provided Vercel URL

## Testing Locally

### Backend (Flask API)

```bash
# Install dependencies
pip install -r requirements.txt

# Make sure mnist_model_weights.npz is in the directory

# Run the Flask server
python app.py

# Server runs on http://localhost:7860
```

### Frontend (Static Files)

```bash
# Use any static file server, e.g., Python's http.server
python -m http.server 8000

# Open http://localhost:8000 in your browser

# Update script.js to point to http://localhost:7860/predict for local testing
```

## API Endpoint

### POST /predict

**Request:**
```json
{
  "image": "base64_encoded_image_string"
}
```

**Response:**
```json
{
  "digit": 7,
  "probabilities": [0.02, 0.01, 0.03, 0.05, 0.01, 0.02, 0.01, 0.82, 0.02, 0.01],
  "top3": [
    {"digit": 7, "confidence": 0.82},
    {"digit": 3, "confidence": 0.05},
    {"digit": 2, "confidence": 0.03}
  ]
}
```

## Model Details

- **Architecture**: 3-layer neural network (784 → 128 → 64 → 10)
- **Activation**: ReLU for hidden layers, Softmax for output
- **Training**: 1000 epochs with mini-batch SGD (batch size 64)
- **Learning Rate**: Cosine annealing with warmup
- **Accuracy**: ~97% on MNIST test set

## Preprocessing Pipeline

1. Canvas captures drawing as PNG/JPEG
2. Convert to base64 and send to API
3. Backend decodes → PIL Image
4. Invert colors (255 - pixel_values)
5. Resize to 28×28 grayscale
6. Normalize to [0, 1]
7. Flatten to 784-dim vector
8. Forward pass through loaded weights

## Cost

Completely free:
- **Vercel**: Free tier for static hosting
- **Hugging Face Spaces**: Free tier for Docker containers

## Success Criteria

- ✅ Drawing feels responsive (300ms debounce)
- ✅ Predictions accurate for clear digits
- ✅ Design feels brutalist (bold Georgia, thick borders)
- ✅ All functionality works on free tier
- ✅ No paid services required

## Troubleshooting

**CORS errors**: Make sure Flask-CORS is installed and CORS(app) is called in app.py

**Poor predictions**:
- Ensure colors are inverted correctly (white digit on black background for model)
- Check that image is properly resized to 28×28
- Verify model weights are loaded correctly

**HF Space not starting**:
- Check that mnist_model_weights.npz is in the repository
- Verify all dependencies are in requirements.txt
- Check Space logs for errors

**Canvas not drawing**:
- Check browser console for JavaScript errors
- Verify touch-action: none is set in CSS
- Test with both mouse and touch if on mobile

## License

Free to use and modify for educational purposes.
