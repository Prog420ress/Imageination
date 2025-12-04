# Windows 11 Setup Checklist (No WSL)

Complete this checklist to get your Image Checkpoint system running on Windows 11 without WSL.

---

## ✅ Phase 1: Prerequisites (Windows Setup)

- [ ] **Install Python 3.10+**
  - [ ] Download from https://www.python.org/downloads/
  - [ ] ✅ Check "Add Python to PATH" during installation
  - [ ] Complete installation
  - [ ] Restart your computer

- [ ] **Verify Python Installation**
  - [ ] Open Command Prompt (Win + R, type `cmd`)
  - [ ] Run: `python --version`
  - [ ] Should show: Python 3.x.x

- [ ] **Install Node.js LTS** (optional, only for dashboard UI)
  - [ ] Download from https://nodejs.org/
  - [ ] Install LTS version
  - [ ] Verify: `node --version` and `npm --version`

---

## ✅ Phase 2: Project Setup

- [ ] **Create Project Folder**
  - [ ] Create: `C:\Users\YourName\image-checkpoint`
  - [ ] Navigate into it in Command Prompt

- [ ] **Download Repository**
  - [ ] Option A: Clone with Git: `git clone https://github.com/Prog420ress/image_checkpoint.git .`
  - [ ] Option B: Download ZIP and extract

- [ ] **Create Virtual Environment**
  ```cmd
  python -m venv venv
  ```
  - [ ] Completed without errors

- [ ] **Activate Virtual Environment**
  ```cmd
  venv\Scripts\activate.bat
  ```
  - [ ] See `(venv)` prefix in prompt

- [ ] **Install Python Dependencies**
  ```cmd
  pip install -r requirements.txt
  ```
  - [ ] All packages installed successfully
  - [ ] No errors or warnings

---

## ✅ Phase 3: Choose Your Scripting Style

Choose **ONE** of the two options:

### Option A: Batch Scripts (Simpler) ⭐

- [ ] Copy these files to your project root:
  - [ ] `install_tagging_deps.bat`
  - [ ] `tagging_pipeline.bat`
  - [ ] `backup_database.bat`

### Option B: PowerShell Scripts (More Features)

- [ ] Copy these files to your project root:
  - [ ] `Install-TaggingDeps.ps1`
  - [ ] `Tagging-Pipeline.ps1`
  - [ ] `Backup-Database.ps1`

- [ ] Enable PowerShell script execution:
  ```powershell
  Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
  ```
  - [ ] Confirmed with "Y"

**Or keep both!** There's no conflict between .bat and .ps1 files.

---

## ✅ Phase 4: AI Model Setup

- [ ] **Download AI Tagging Model** (~1.5GB, one time)

  **Batch version:**
  ```cmd
  install_tagging_deps.bat
  ```

  **PowerShell version:**
  ```powershell
  .\Install-TaggingDeps.ps1
  ```

  - [ ] Model downloading...
  - [ ] Download completed successfully
  - [ ] Model located at: `./models/wd14-tagger/`

---

## ✅ Phase 5: Database Setup

- [ ] **Create Supabase Account**
  - [ ] Go to https://supabase.com/
  - [ ] Sign up for free account
  - [ ] Create new project

- [ ] **Setup Database Schema**
  - [ ] Open Supabase SQL Editor
  - [ ] Copy contents of `setup_image_db_v2.sql`
  - [ ] Paste and execute in SQL Editor
  - [ ] Tables created successfully

- [ ] **Get Connection Details**
  - [ ] Copy database connection string from Supabase
  - [ ] Note your database credentials:
    - [ ] Host: `[project].db.supabase.co`
    - [ ] User: `postgres`
    - [ ] Password: `[your password]`
    - [ ] Database: `postgres`

- [ ] **Configure .env File**
  - [ ] Copy: `.env.example` → `.env`
  - [ ] Edit `.env` with your details:
    ```
    IMAGE_STORAGE_PATH=D:\My_Images
    ORGANIZED_STORAGE_PATH=D:\organized_images
    DATABASE_URL=postgresql://user:password@host/database
    BACKUP_DIR=D:\database_backups
    ```
  - [ ] Save file

---

## ✅ Phase 6: First Test Run

### Test with Sample Images

- [ ] **Prepare Test Folder**
  - [ ] Create folder: `D:\Test_Images`
  - [ ] Copy 10-20 sample images to test

- [ ] **Run Tagging Pipeline**

  **Batch:**
  ```cmd
  tagging_pipeline.bat
  ```

  **PowerShell:**
  ```powershell
  .\Tagging-Pipeline.ps1
  ```

  - [ ] Select test folder when prompted
  - [ ] Use symlinks? Answer: `y`
  - [ ] Manual review? Answer: `y`
  - [ ] Wait for completion (should be quick with 10-20 images)
  - [ ] Check output in `organized_images/` folder

- [ ] **Verify Results**
  - [ ] Open: `organized_images/` folder
  - [ ] See subfolder structure? (character/style/etc)
  - [ ] Images organized correctly?
  - [ ] Success! ✓

---

## ✅ Phase 7: Setup Automated Backups

- [ ] **Configure Backup Schedule**

  **Batch:**
  ```cmd
  backup_database.bat
  ```
  Select option 1 (Setup), then enter:
  - [ ] Backup time: `02:00` (2 AM daily)
  - [ ] Backup folder: `D:\database_backups`
  - [ ] Task created successfully

  **PowerShell:**
  ```powershell
  .\Backup-Database.ps1 -BackupTime "02:00" -BackupDir "D:\database_backups"
  ```
  - [ ] Task created successfully

- [ ] **Verify Backup Task**
  - [ ] Open Task Scheduler: `Win + R` → `taskmgr.exe`
  - [ ] Look for: `ImageDatabaseBackup`
  - [ ] Verify scheduled time and frequency
  - [ ] Task exists? ✓

---

## ✅ Phase 8: Full Run (Production)

- [ ] **Prepare Image Folder**
  - [ ] Point to: `D:\My_Images` (your full library)
  - [ ] Ensure folder exists and has read permissions

- [ ] **Run Full Tagging**

  **Batch:**
  ```cmd
  tagging_pipeline.bat
  ```

  **PowerShell:**
  ```powershell
  .\Tagging-Pipeline.ps1 -ImageFolder "D:\My_Images" -UseSymlink
  ```

  - [ ] Large library? Run overnight
  - [ ] Tagging in progress...
  - [ ] Tagging complete? ✓
  - [ ] Review organized structure

- [ ] **Import to Database**
  ```cmd
  python bulk_import_example.py
  ```
  - [ ] Images importing...
  - [ ] Import complete? ✓

---

## ✅ Phase 9: Start Dashboard (Optional)

- [ ] **Start Backend**
  - [ ] Terminal 1: `python app.py`
  - [ ] Wait for: "Uvicorn running on http://127.0.0.1:8000"
  - [ ] Running? ✓

- [ ] **Start Frontend** (if installed Node.js)
  - [ ] Terminal 2: `cd frontend && npm start`
  - [ ] Browser opens to http://localhost:3000
  - [ ] Dashboard loads? ✓

---

## ✅ Phase 10: Ongoing Usage

- [ ] **New Images Arrive**
  - [ ] Copy to subfolder in `D:\My_Images`
  - [ ] Run `tagging_pipeline.bat` again (just for new folder)
  - [ ] Takes minutes instead of hours
  - [ ] Complete? ✓

- [ ] **Automatic Backups**
  - [ ] Run nightly at scheduled time
  - [ ] Check `D:\database_backups/` occasionally
  - [ ] Backup files appear? ✓

- [ ] **Search/Browse Images**
  - [ ] Use dashboard UI (http://localhost:3000)
  - [ ] Or browse `D:\organized_images/` directly
  - [ ] Working? ✓

---

## ✅ Troubleshooting Checklist

If something doesn't work:

- [ ] **Python errors?**
  - [ ] Run: `python --version`
  - [ ] Installed and in PATH? Check and fix
  - [ ] Virtual environment activated? Run `venv\Scripts\activate.bat`

- [ ] **Script won't run?**
  - [ ] Batch: Try running from Command Prompt (not PowerShell)
  - [ ] PowerShell: Try running as Administrator
  - [ ] PowerShell: Set execution policy first

- [ ] **Model download fails?**
  - [ ] Check internet connection
  - [ ] Try running as Administrator
  - [ ] Run again (sometimes temporary network issue)

- [ ] **Database connection fails?**
  - [ ] Double-check `.env` file credentials
  - [ ] Verify Supabase project is ACTIVE
  - [ ] Test connection manually first

- [ ] **Out of disk space?**
  - [ ] Use symlinks instead of copies (automatic with scripts)
  - [ ] Check `D:\organized_images` (should be <1GB)

- [ ] **Images not organizing correctly?**
  - [ ] Check manual review step (was it skipped?)
  - [ ] Review `organized_images/` folder structure
  - [ ] Manually correct misfiled images if needed

See **WINDOWS_SCRIPTS_README.md** for more help!

---

## 📊 Success Criteria

You're done when:

- ✅ Python installed and in PATH
- ✅ Virtual environment created and activated
- ✅ Batch OR PowerShell scripts ready
- ✅ AI model downloaded to `./models/wd14-tagger/`
- ✅ Supabase database created and tables initialized
- ✅ `.env` file configured with all paths/credentials
- ✅ Test run completed successfully (10-20 sample images)
- ✅ Full run completed (your entire library tagged)
- ✅ Database import completed
- ✅ Backup scheduled in Windows Task Scheduler
- ✅ Dashboard running and accessible (optional)
- ✅ Can browse organized images and backups

---

## 📚 Documentation Reference

After completing this checklist:

| Question | Read |
|----------|------|
| How does everything work? | `README.md` |
| How do I run the scripts? | `WINDOWS_SCRIPTS_README.md` |
| Step-by-step setup? | `WINDOWS_QUICKSTART.md` |
| Tagging details? | `TAGGING_GUIDE.md` |
| Database details? | `README.md` |
| Comparision to bash? | `MIGRATION_GUIDE.md` |

---

## 🎯 Next Steps After Setup

1. **First Week:** Tag all your images, review organization
2. **Ongoing:** Add new images as they arrive, let backups run
3. **Use Dashboard:** Browse, search, and organize via web UI
4. **API Integration:** Optionally setup CivitAI/HuggingFace sync
5. **Enjoy:** Your organized image library! 🎨

---

## 💾 Important Reminders

- ✅ Keep virtual environment activated when running scripts
- ✅ Keep `.env` file secure (never share it)
- ✅ Let large tagging jobs run overnight (don't interrupt)
- ✅ Check backups are running nightly
- ✅ Keep original images on D: drive
- ✅ Keep database safe (backup to multiple locations)

---

**You're all set! Enjoy your organized image library!** 🚀

Got stuck? See the troubleshooting guides or check documentation. No WSL needed! 🎉
