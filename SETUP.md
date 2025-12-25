# Quick Setup Guide

## Prerequisites Checklist

- [ ] Python 3.10+ installed
- [ ] Git installed
- [ ] Hugging Face account created
- [ ] Vercel account created (or Vercel CLI installed)

## Critical First Step: Generate Model Weights

**⚠️ YOU MUST DO THIS FIRST** - The app will not work without model weights.

```bash
# Install TensorFlow (only needed for training)
pip install tensorflow numpy

# Run the training script
python mnist_attempt1.py

# Wait 30-60 minutes for training to complete
# This creates mnist_model_weights.npz
```

## Backend Deployment (Hugging Face Spaces)

### 1. Create a New Space

1. Go to https://huggingface.co/spaces
2. Click "Create new Space"
3. Fill in:
   - **Space name**: `mnist-classifier` (or your choice)
   - **License**: `mit`
   - **Select SDK**: `Docker`
   - **Visibility**: `Public` (required for free tier)
4. Click "Create Space"

### 2. Push Backend Files

```bash
# Clone your new Space
git clone https://huggingface.co/spaces/YOUR_USERNAME/mnist-classifier
cd mnist-classifier

# Copy backend files (from mnist_interactive directory)
# Copy these files: app.py, requirements.txt, Dockerfile, mnist_model_weights.npz

# Commit and push
git add .
git commit -m "Deploy MNIST classifier API"
git push
```

### 3. Wait for Build

- Go to your Space URL: `https://huggingface.co/spaces/YOUR_USERNAME/mnist-classifier`
- Wait for the Docker build to complete (2-5 minutes)
- Check the "Logs" tab if there are errors
- Once running, test the API: `https://YOUR_USERNAME-mnist-classifier.hf.space`

### 4. Note Your API URL

Your backend is now at:
```
https://YOUR_USERNAME-mnist-classifier.hf.space/predict
```

## Frontend Configuration & Deployment

### 1. Update API Endpoint

Edit `script.js` line 2:

```javascript
// Change this:
const API_ENDPOINT = 'YOUR_HUGGINGFACE_SPACE_URL/predict';

// To this (with your actual Space name):
const API_ENDPOINT = 'https://YOUR_USERNAME-mnist-classifier.hf.space/predict';
```

### 2. Deploy to Vercel

**Option A: Vercel CLI** (Recommended)

```bash
# Install Vercel CLI globally
npm install -g vercel

# Deploy from the mnist_interactive directory
cd mnist_interactive
vercel

# Follow prompts:
# - Set up and deploy? Y
# - Which scope? [select your account]
# - Link to existing project? N
# - Project name? mnist-interactive
# - In which directory is your code located? ./
# - Want to override settings? N

# Your app will be live at the provided URL
```

**Option B: Vercel Dashboard**

1. Go to https://vercel.com/new
2. Import your Git repository (or upload the mnist_interactive folder)
3. Vercel will auto-detect the static site
4. Click "Deploy"
5. Your app will be live in 1-2 minutes

## Testing Your Deployment

1. Open your Vercel URL
2. Draw a digit on the canvas
3. Wait 300ms after you stop drawing
4. You should see predictions appear

### If predictions don't work:

1. **Check browser console** (F12) for errors
2. **Check CORS**: Make sure Flask-CORS is installed
3. **Check HF Space logs** for backend errors
4. **Test API directly**:
   ```bash
   curl https://YOUR_USERNAME-mnist-classifier.hf.space/
   # Should return: {"status": "MNIST Digit Classifier API is running", ...}
   ```

## Local Testing (Optional)

### Test Backend Locally

```bash
# Install dependencies
pip install -r requirements.txt

# Make sure mnist_model_weights.npz is present
ls mnist_model_weights.npz

# Run Flask
python app.py

# Should see: Running on http://0.0.0.0:7860
```

### Test Frontend Locally

```bash
# Option 1: Python HTTP server
python -m http.server 8000

# Option 2: Node.js HTTP server
npx http-server -p 8000

# Open http://localhost:8000

# Update script.js temporarily:
# const API_ENDPOINT = 'http://localhost:7860/predict';
```

## Common Issues

### "No module named 'flask'"
```bash
pip install -r requirements.txt
```

### "mnist_model_weights.npz not found"
You forgot to run the training script! See "Critical First Step" above.

### CORS errors in browser
Make sure `flask-cors` is installed and `CORS(app)` is called in app.py.

### HF Space stuck on "Building"
Check the Space logs. Usually missing files or dependency errors.

### Canvas not drawing
Check browser console. Make sure JavaScript is enabled.

### Predictions always the same number
Check image preprocessing - colors might not be inverted correctly.

## Files You Need for Deployment

### Backend (Hugging Face Spaces)
- ✅ app.py
- ✅ requirements.txt
- ✅ Dockerfile
- ✅ mnist_model_weights.npz (MUST GENERATE FIRST!)

### Frontend (Vercel)
- ✅ index.html
- ✅ style.css
- ✅ script.js (with updated API_ENDPOINT)
- ✅ vercel.json

## Next Steps After Deployment

1. Share your Vercel URL with others
2. Try different digits and styles
3. Check prediction confidence scores
4. View the training code in the expandable section
5. Customize colors in style.css if desired

## Free Tier Limits

- **Hugging Face**: 2 CPU cores, 16GB RAM, always-on
- **Vercel**: 100GB bandwidth/month, unlimited requests

Both are more than enough for this project!

## Support

If you encounter issues:

1. Check browser console (F12)
2. Check HF Space logs
3. Verify all files are present
4. Test API endpoint directly
5. Make sure mnist_model_weights.npz exists

Enjoy your brutalist digit classifier! 🎨🔢
