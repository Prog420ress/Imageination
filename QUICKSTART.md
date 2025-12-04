# 🚀 Quick Start Guide - StableDiffussion_Images Database

## ✅ What's Been Created

Your Supabase project is ready! Here's what you have:

### Project Details
- **Project ID**: `aftnmdoxunjrjgjahqwy`
- **Region**: US East 1
- **Status**: ACTIVE_HEALTHY
- **Cost**: Free tier ($0/month)

### Files in Your Workspace
1. **setup_image_db.sql** - Database schema (run this first!)
2. **image_db_manager.py** - Python helper for managing images
3. **SETUP_INSTRUCTIONS.md** - Detailed setup guide
4. **QUICKSTART.md** - This file

---

## 🔧 Setup in 3 Steps

### Step 1: Initialize Your Database
1. Go to https://supabase.com/dashboard
2. Open project **StableDiffussion_Images**
3. Click **SQL Editor** → **New Query**
4. Copy the entire contents of `setup_image_db.sql`
5. Paste into the editor and click **Run**
6. ✅ Database tables created!

### Step 2: Get Your Connection Details
1. In Supabase: **Project Settings** → **Database**
2. Copy:
   - **Host** (looks like: `your-project.db.supabase.co`)
   - **Password** (auto-generated during project creation)
   - Default **User**: `postgres`
   - Default **Port**: `5432`

### Step 3: Update Python Script (Optional)
Edit `image_db_manager.py` line 165-171:
```python
db_config = {
    'host': 'your-actual-host.db.supabase.co',
    'database': 'postgres',
    'user': 'postgres',
    'password': 'your-actual-password'
}
```

Then test:
```bash
python3 image_db_manager.py
```

---

## 📊 Database Structure

```
images (photos)
  ├── characters (who's in the image)
  ├── styles (art style: anime, watercolor, etc.)
  ├── tags (general tags: NSFW, portrait, etc.)
  └── ml_models (what AI analyzed this image)
```

---

## 💡 Common Tasks

### Add a Character
```python
from image_db_manager import ImageDatabaseManager

manager = ImageDatabaseManager(**db_config)
manager.add_character("Asuna", "Sword Art Online character")
manager.close()
```

### Add an Image and Tag It
```python
img_id = manager.add_image("photo.png", "/path/to/photo.png")
manager.tag_image_with_character(img_id, "Asuna")
manager.tag_image_with_style(img_id, "Anime")
manager.tag_image_with_tag(img_id, "NSFW")
```

### Search Images
```python
# Find all Asuna images
results = manager.search_by_character("Asuna")

# Find anime-style images
results = manager.search_by_style("Anime")

# Find NSFW images
results = manager.get_nsfw_images()
```

### Record ML Model Analysis
```python
manager.add_model("YOLOv8", "object_detection", "8.0")
manager.record_model_analysis(
    image_id=img_id,
    model_name="YOLOv8",
    nsfw_score=0.85,
    nsfw_classification="NSFW"
)
```

---

## 🔍 Direct SQL Queries

You can also query directly in Supabase SQL Editor:

**Get all images with metadata:**
```sql
SELECT * FROM image_with_metadata;
```

**Find images by character:**
```sql
SELECT i.filename FROM images i
JOIN image_characters ic ON i.id = ic.image_id
JOIN characters c ON ic.character_id = c.id
WHERE c.name = 'Asuna';
```

**Find NSFW content:**
```sql
SELECT * FROM nsfw_analysis WHERE nsfw_score > 0.7;
```

**Images by character AND style:**
```sql
SELECT i.filename FROM images i
JOIN image_characters ic ON i.id = ic.image_id
JOIN image_styles ist ON i.id = ist.image_id
JOIN characters c ON ic.character_id = c.id
JOIN styles s ON ist.style_id = s.id
WHERE c.name = 'Asuna' AND s.name = 'Anime';
```

---

## 📚 Next Steps

1. **Bulk Import Images**: Use the Python script to batch upload images
2. **Add ML Pipeline**: Integrate with image recognition models
3. **Build UI**: Create a web interface (React/Vue) to browse images
4. **API Access**: Use Supabase REST API for external access

---

## ⚙️ Python Dependencies

```bash
pip install psycopg2-binary
```

---

## 🆘 Troubleshooting

**"Error: connection refused"**
- Check your host, username, and password
- Verify project is in ACTIVE_HEALTHY state

**"Relation does not exist"**
- Make sure you ran setup_image_db.sql in SQL Editor
- Check that there are no errors in the setup output

**"Unique constraint violated"**
- You're trying to add a duplicate character/style/tag
- Query existing ones first with `get_character_by_name()`, etc.

---

**Questions?** See SETUP_INSTRUCTIONS.md for more details!
