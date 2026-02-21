# 🚀 Complete Setup Guide - Image Captioning Application

**Welcome!** This guide walks you through setting up and running the Image Captioning application step-by-step. Follow each section carefully.

---

## 📋 Prerequisites Checklist

Before starting, verify you have:

- [ ] Python 3.9 or higher installed
- [ ] Administrator access to install packages
- [ ] 8GB+ RAM (16GB recommended)
- [ ] ~2GB free disk space (for model downloads)
- [ ] Git (optional, for version control)

**Check Python version:**
```bash
python --version        # Windows (PowerShell/CMD)
python3 --version       # macOS/Linux
```

Should show: `Python 3.9.x` or higher

---

## 🎯 Section 1: Virtual Environment Setup

### Windows (PowerShell)

**Step 1: Open PowerShell as Regular User**
- Press: `Windows key + X`
- Select: "Windows PowerShell" (NOT Administrator)
- Run:
```powershell
# Navigate to project directory
cd "d:\Users data\Documents\AI Engnieeering Projects\Project 11 - Multimodel\image-captioning-app"
```

**Step 2: Fix Execution Policy (if needed)**
```powershell
# Only if you get "execution policy" error
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser -Force
```

**Step 3: Create Virtual Environment**
```powershell
# This creates a "venv" folder
python -m venv venv
```

**Step 4: Activate Virtual Environment**
```powershell
# Should see (venv) in your terminal prompt after this
.\venv\Scripts\Activate.ps1
```

✅ **Success**: Prompt changes to show `(venv)` prefix

---

### Windows (Command Prompt)

**Step 1: Open Command Prompt**
- Press: `Windows key + R`
- Type: `cmd` and press Enter
- Run:
```cmd
cd "d:\Users data\Documents\AI Engnieeering Projects\Project 11 - Multimodel\image-captioning-app"
```

**Step 2: Create Virtual Environment**
```cmd
python -m venv venv
```

**Step 3: Activate Virtual Environment**
```cmd
# Should see (venv) in your prompt
venv\Scripts\activate.bat
```

✅ **Success**: Prompt shows `(venv)` prefix

---

### macOS

**Step 1: Open Terminal**
- Press: `Command + Space`
- Type: `terminal` and press Enter

**Step 2: Navigate to Directory**
```bash
cd ~/Documents/AI\ Engineering\ Projects/Project\ 11\ -\ Multimodel/image-captioning-app
```

**Step 3: Create Virtual Environment**
```bash
python3 -m venv venv
```

**Step 4: Activate Virtual Environment**
```bash
source venv/bin/activate
```

✅ **Success**: Prompt shows `(venv)` prefix

---

### Linux (Ubuntu/Debian)

**Step 1: Open Terminal**
- Press: `Ctrl + Alt + T`

**Step 2: Navigate to Directory**
```bash
cd ~/Documents/AI\ Engineering\ Projects/Project\ 11\ -\ Multimodel/image-captioning-app
```

**Step 3: Create Virtual Environment**
```bash
python3 -m venv venv
```

**Step 4: Activate Virtual Environment**
```bash
source venv/bin/activate
```

✅ **Success**: Prompt shows `(venv)` prefix

---

## 📦 Section 2: Install Dependencies

**⚠️ IMPORTANT**: Your virtual environment **MUST be activated** (see Section 1)

### For Everyone (with venv activated)

**Step 1: Upgrade pip (recommended)**
```bash
pip install --upgrade pip
```

**Step 2: Install All Dependencies**
```bash
pip install -r requirements.txt
```

⏱️ **Patience**: First installation may take **5-15 minutes** as it downloads models (~1.2GB)

**Progress indicators:**
- Downloading torch (700MB)
- Downloading transformers (200MB)
- Downloading clip (100MB)
- Installing other packages

✅ **Success**: Last line shows `Successfully installed ...`

---

### Optional: GPU Support (NVIDIA Only)

If you have an NVIDIA GPU and want to use it:

```bash
# CUDA 11.8 support:
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# OR CUDA 12.1 support:
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
```

**Verify GPU support:**
```python
python -c "import torch; print('GPU Available:', torch.cuda.is_available()); print('Device:', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU')"
```

---

## ⚙️ Section 3: Configuration

The `.env` file is **pre-configured** with good defaults. You can skip this section unless you need to customize.

### View Configuration
```bash
# Windows PowerShell/CMD
type .env

# macOS/Linux
cat .env
```

### Edit Configuration (if needed)

**Windows**: Open with Notepad
```cmd
notepad .env
```

**macOS/Linux**: Open with nano editor
```bash
nano .env
```

### Key Configuration Options

| Setting | Default | Meaning |
|---------|---------|---------|
| `DEVICE` | `cuda` | Use GPU (cuda) or CPU (cpu) |
| `CLIP_MODEL_NAME` | `ViT-B/32` | Vision model size |
| `API_PORT` | `8000` | Backend API port |
| `STREAMLIT_PORT` | `8501` | Frontend UI port |

**To use CPU only** (if GPU issues):
```
DEVICE=cpu
```

**Save and exit**:
- Nano: `Ctrl + X`, then `Y`, then `Enter`
- Notepad: `Ctrl + S`, then close

---

## 🧪 Section 4: Quick Test (Optional)

Test that everything is installed correctly:

```bash
# Make sure venv is activated!
python run_demo.py
```

This runs automatic tests for:
- ✅ Model loading
- ✅ Image captioning
- ✅ Image analysis
- ✅ Configuration

**If all tests pass**: You're ready to run! 🎉

---

## 🎬 Section 5: Running the Application

### Option A: RECOMMENDED - Run Both Backend & Frontend

**Terminal 1 (Backend API):**
```bash
python backend/main.py
```

Expected output:
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

✅ **Backend Ready**: Leave this terminal running

---

**Terminal 2 (Frontend UI) - NEW TERMINAL:**

*Important: Open a NEW terminal window*

Windows PowerShell:
```powershell
cd "d:\Users data\Documents\AI Engnieeering Projects\Project 11 - Multimodel\image-captioning-app"
.\venv\Scripts\Activate.ps1
streamlit run frontend/app.py
```

Windows CMD:
```cmd
cd "d:\Users data\Documents\AI Engnieeering Projects\Project 11 - Multimodel\image-captioning-app"
venv\Scripts\activate.bat
streamlit run frontend/app.py
```

macOS/Linux:
```bash
cd ~/Documents/AI\ Engineering\ Projects/Project\ 11\ -\ Multimodel/image-captioning-app
source venv/bin/activate
streamlit run frontend/app.py
```

Expected output:
```
  You can now view your Streamlit app in your browser.
  Local URL: http://localhost:8501
```

✅ **Frontend Ready**: Your browser should open automatically

---

### Option B: Backend Only (for API testing)

If you only want to test the API:

```bash
python backend/main.py
```

Then open in browser:
- **Interactive API docs**: http://localhost:8000/docs
- **Alternative docs**: http://localhost:8000/redoc

---

### Option C: Frontend Only

If backend is running in another terminal/machine:

```bash
streamlit run frontend/app.py
```

---

## 🌐 Accessing the Application

### Web Interface (Streamlit Frontend)

**URL**: http://localhost:8501

**Features:**
- 📸 Upload image
- 🚀 Generate captions
- 🎞️ Batch processing multiple images
- 🔍 Image analysis with CLIP embeddings

---

### API Documentation (FastAPI Backend)

**Interactive Docs**: http://localhost:8000/docs

**Features:**
- 📖 Try API endpoints directly
- 📤 Upload test images
- 📊 See request/response examples

---

### API Endpoints

**Generate Caption:**
```
POST http://localhost:8000/caption
```

**Batch Caption:**
```
POST http://localhost:8000/caption/batch
```

**Analyze Image:**
```
POST http://localhost:8000/analyze
```

**Health Check:**
```
GET http://localhost:8000/health
```

---

## 💡 Troubleshooting

### Problem: Virtual Environment Won't Activate

**Windows PowerShell:**
```powershell
# Set execution policy
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser -Force

# Then try activation again
.\venv\Scripts\Activate.ps1
```

**Windows CMD:**
```cmd
# Just use activate.bat
venv\Scripts\activate.bat
```

---

### Problem: Port Already in Use

**Error**: `Address already in use` on port 8000 or 8501

**Solution 1: Stop previous process**
```bash
# Windows: Find process
netstat -ano | findstr :8000

# macOS/Linux: Find process
lsof -i :8000
```

**Solution 2: Use different port**

Edit `.env`:
```
API_PORT=8001          # Change backend port
STREAMLIT_PORT=8502    # Change frontend port
```

---

### Problem: CUDA/GPU Not Detected

**Check GPU status:**
```python
python -c "import torch; print(torch.cuda.is_available()); print(torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU only')"
```

**Use CPU instead:**

Edit `.env`:
```
DEVICE=cpu
```

---

### Problem: Out of Memory

**For 8GB RAM:**

Edit `.env`:
```
CLIP_MODEL_NAME=ViT-B/32    # Smallest model
IMAGE_MAX_SIZE=512           # Smaller images
```

---

### Problem: Dependencies Won't Install

**Try reupgrading pip:**
```bash
pip install --upgrade pip setuptools wheel

# Then retry
pip install -r requirements.txt
```

---

### Problem: Models Download Fails

**Check internet connection:**
```bash
python -c "import requests; print('Internet OK' if requests.get('https://www.google.com').status_code == 200 else 'No internet')"
```

**Manual model download:**
```python
python -c "import clip; import transformers; clip.load('ViT-B/32'); transformers.AutoTokenizer.from_pretrained('gpt2'); transformers.AutoModelForCausalLM.from_pretrained('gpt2')"
```

---

## 📊 First Run Expectations

**Initial Startup (first time only):**
- ⏱️ 30-60 seconds to load models
- 💾 ~2GB downloaded automatically
- 🔄 Subsequent runs load from cache (5-10 seconds)

**Caption Generation:**
- 🖥️ GPU (CUDA): 1-2 seconds per image
- 💻 CPU: 5-10 seconds per image

---

## ✅ Success Checklist

After setup, verify:

- [ ] Virtual environment created
- [ ] Dependencies installed
- [ ] Backend API running (port 8000)
- [ ] Frontend UI accessible (port 8501)
- [ ] Can upload and caption images
- [ ] Batch processing works
- [ ] Image analysis shows embeddings

---

## 🚀 Next Steps

### Try the Application

1. **Upload an image** via the web interface
2. **Generate captions** using different parameters
3. **Experiment** with temperature and top_p settings
4. **Try batch processing** with multiple images

### Explore the Code

- `backend/main.py` - REST API endpoints
- `models/caption_model.py` - CLIP+GPT model
- `frontend/app.py` - Streamlit interface
- `utils/` - Helper utilities

### Extend the Application

- Add database to save captions
- Implement user authentication
- Deploy to cloud (Heroku, AWS, etc.)
- Add image quality assessment

---

## 📞 Support Resources

### Logs

Check application logs for errors:
```bash
# Windows
Get-Content -Wait logs/app.log

# macOS/Linux
tail -f logs/app.log
```

### Documentation

- [Full README](README.md) - Complete documentation
- [FastAPI Docs](https://fastapi.tiangolo.com/) - API framework
- [Streamlit Docs](https://streamlit.io/) - Frontend framework

### Common Issues

See the [Troubleshooting](#troubleshooting) section above

---

## 🎓 Learning Tips

1. **Start simple**: Upload one image and generate captions
2. **Experiment**: Adjust temperature to see how it affects output
3. **Explore the API**: Visit http://localhost:8000/docs
4. **Review logs**: Check logs/ folder to understand what's happening
5. **Read code comments**: Full comments explain each function

---

## 🎉 You're All Set!

**Congratulations!** You now have a production-ready image captioning system running locally.

**Quick recap:**
- ✅ Virtual environment isolates dependencies
- ✅ CLIP provides vision understanding
- ✅ GPT-2 generates natural descriptions
- ✅ FastAPI serves via REST API
- ✅ Streamlit provides beautiful UI

**Need help?** Check the FAQ in README.md or review the code comments.

**happy captioning!** 🎬📸✨

---

**Last Updated**: February 2024 | **Version**: 1.0.0
