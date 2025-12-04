# 🪟 Windows 11 Setup Guide - Get Project Files to Your Machine

Your project files are currently in this cloud workspace. Here's how to get them to your Windows 11 machine.

---

## Option 1: Download Files (Easiest)

### Step 1: Create Project Folder
On your Windows machine:
```
C:\Users\YourName\image-dashboard\
```
Or on D: drive if you prefer:
```
D:\Projects\image-dashboard\
```

### Step 2: Download Files
I'll provide you with a list of all files. You can:
- **Copy-paste** them one by one from this workspace
- **Download as ZIP** if the workspace supports it
- Use **Git** to clone (if you set that up)

### Step 3: File Structure
Once downloaded, your folder should look like:
```
image-dashboard/
├── app.py
├── requirements.txt
├── .env.example
├── backend setup scripts (all the .py files)
├── database schemas (all the .sql files)
├── documentation (all the .md files)
└── frontend/
    ├── package.json
    ├── src/
    └── (React code structure)
```

---

## Step-by-Step Installation

### 1. Install Python 3.13
- Download from https://www.python.org/downloads/
- Choose Python 3.13 (latest stable)
- **Important**: Check "Add Python to PATH"

### 2. Verify Python Works
Open Command Prompt (Win + R, type `cmd`):
```bash
python --version
# Should show: Python 3.13.x
```

### 3. Install Node.js
- Download from https://nodejs.org/
- Get the LTS version
- Run installer

### 4. Verify Node Works
```bash
node --version
npm --version
```

### 5. Navigate to Project Folder
```bash
cd C:\Users\YourName\image-dashboard
# Or wherever you put it
```

### 6. Create Python Virtual Environment
```bash
python -m venv venv
```

### 7. Activate Virtual Environment
```bash
# Windows Command Prompt:
venv\Scripts\activate

# Or if using PowerShell:
venv\Scripts\Activate.ps1
```

You should see `(venv)` at the start of your prompt.

### 8. Install Python Dependencies
```bash
pip install -r requirements.txt
```
This takes a few minutes.

### 9. Setup Environment File
```bash
# Copy template
copy .env.example .env

# Edit .env with Notepad (or your favorite editor)
notepad .env
```

Fill in:
```
IMAGE_STORAGE_PATH=D:/My_Images
ORGANIZED_STORAGE_PATH=D:/organized_images
DATABASE_URL=postgresql://...
CIVITAI_API_KEY=your_key
HUGGINGFACE_TOKEN=your_token
TENSORART_API_KEY=your_key
```

### 10. Install React Dependencies
```bash
cd frontend
npm install
cd ..
```
This takes a few minutes.

### 11. Run the Dashboard

**Terminal 1 - Backend:**
```bash
python app.py
```
You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm start
```
Browser should open to http://localhost:3000

---

## Troubleshooting Windows Setup

### "python: command not found"
- Reinstall Python
- Make sure "Add to PATH" is checked
- Restart Command Prompt after install

### "venv is not recognized"
- Make sure you're in the right folder
- Try: `python -m venv venv` (not just `venv`)

### "npm: command not found"
- Install Node.js
- Restart Command Prompt after install

### "ModuleNotFoundError"
- Make sure venv is activated: `(venv)` at start of prompt
- Run: `pip install -r requirements.txt` again

### "Port 8000 already in use"
- Change port in app.py: `uvicorn.run(app, host="0.0.0.0", port=8001)`

### "npm start won't open browser"
- Manually go to http://localhost:3000

---

## Moving Forward

Once you have everything working locally:

1. **Download your AI model** (one-time, ~1.5GB):
   ```bash
   bash install_tagging_deps.sh
   ```

2. **Setup database** (run SQL in Supabase or local PostgreSQL)

3. **Start using dashboard**:
   - Tag & Organize
   - Search & Browse
   - Sync APIs
   - etc.

---

## File Checklist

You need these files in your project folder:

**Python Scripts (13)**
- [ ] app.py
- [ ] extract_image_metadata.py
- [ ] wd14_tagger_runner.py
- [ ] tagging_with_metadata.py
- [ ] folder_organizer.py
- [ ] tag_review_tool.py
- [ ] tagging_pipeline.py
- [ ] image_db_manager.py
- [ ] bulk_import_example.py
- [ ] civitai_sync.py
- [ ] huggingface_sync.py
- [ ] unified_api_sync.py
- [ ] backup_database.py

**Config Files (3)**
- [ ] requirements.txt
- [ ] .env.example
- [ ] api_config.json

**Database Schemas (3)**
- [ ] setup_image_db_v2.sql
- [ ] setup_image_db_v3_with_metadata.sql

**Documentation (9+)**
- [ ] README.md
- [ ] FINAL_SUMMARY.md
- [ ] DASHBOARD_SETUP.md
- [ ] And all other .md files

**Setup Scripts (1)**
- [ ] install_tagging_deps.sh

---

## Quick Reference

**Start everything:**
```bash
# Terminal 1
python app.py

# Terminal 2
cd frontend
npm start

# Browser
http://localhost:3000
```

**Stop everything:**
```
Ctrl + C in each terminal
```

**Deactivate virtual environment:**
```bash
deactivate
```

---

## Next: Database Setup

Once dashboard is running locally, you need to set up the database. That's the next step!

