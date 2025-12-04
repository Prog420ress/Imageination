# 🏷️ Image Tagging System - Complete Guide

## Overview

This system automates image organization and tagging using **wd14-tagger**, a machine learning model trained on Danbooru tags. It provides:

1. **Automatic tag detection** using AI
2. **Intelligent folder organization** (Character → Style → NSFW Status)
3. **Manual review tool** to verify and correct tags
4. **Database integration** ready

---

## 🚀 Quick Start (5 Steps)

### Step 1: Install Dependencies
```bash
# Run this once to download the model (~1.5GB)
bash install_tagging_deps.sh
```

This downloads:
- wd14-tagger model (~1.5GB)
- Python dependencies
- All tools needed

**Time**: 5-10 minutes (depends on internet speed)

### Step 2: Run the Complete Pipeline
```bash
python tagging_pipeline.py
```

Follow the prompts:
1. Enter your image folder path (e.g., `D:/My_Images`)
2. Enter output directory (e.g., `D:/organized_images`)
3. Choose: copy or symlink (symlink uses less space)

### Step 3: Auto-Detection
The system will:
- Scan all images in your folder
- Detect characters, styles, NSFW content
- Save results as JSON

**Time**: ~1 second per image on CPU

### Step 4: Folder Organization
Images are organized into:
```
D:/organized_images/
├── character_name/
│   ├── art_style/
│   │   ├── SFW/
│   │   └── NSFW/
│   └── another_style/
└── another_character/
```

**Disk usage**: 
- Copy mode: 2x original size (original + copy)
- Symlink mode: ~0.1% extra (just shortcuts)

### Step 5: Manual Review (Optional but Recommended!)
```bash
python tag_review_tool.py tags_output.json
```

This lets you:
- Review AI detections image-by-image
- Correct character names
- Confirm NSFW status
- Skip images you don't want

---

## 📝 Individual Scripts

### 1. `wd14_tagger_runner.py` - Auto-Tagging

**What it does**: Uses AI to detect tags in images

**Usage**:
```bash
python wd14_tagger_runner.py "D:/My_Images" "tags_output.json"
```

**Output**: `tags_output.json` containing:
```json
{
  "D:/My_Images/photo1.png": {
    "characters": [["asuna", 0.95], ["kirito", 0.42]],
    "styles": [["anime", 0.98]],
    "nsfw": [["nsfw", 0.85]],
    "general": [["1girl", 0.99], ...]
  }
}
```

**Speed**: ~1 second per image (CPU)

**What tags are detected**:
- ✅ Character names ("asuna", "rem", etc.)
- ✅ Art styles ("anime", "oil_painting", etc.)
- ✅ NSFW content detection
- ✅ General descriptors ("1girl", "indoors", etc.)

---

### 2. `folder_organizer.py` - Organization

**What it does**: Creates organized folder structure based on tags

**Usage**:
```bash
# Copy mode (uses 2x disk space)
python folder_organizer.py tags_output.json "D:/organized_images"

# Symlink mode (uses ~0.1% extra disk space, faster)
python folder_organizer.py tags_output.json "D:/organized_images" --symlink
```

**Output Structure**:
```
organized_images/
├── asuna/anime/SFW/
│   └── image_001.png
├── asuna/anime/NSFW/
│   └── image_002.png
└── rem/digital_art/SFW/
    └── image_003.png
```

**Why folder structure**:
- Easy to browse and manage
- Quick visual verification
- Matches database structure
- Supports manual reorganization

---

### 3. `tag_review_tool.py` - Manual Verification

**What it does**: Interactive tool to review and correct tags

**Usage**:
```bash
python tag_review_tool.py tags_output.json
```

**Interactive Commands**:
```
n         → Next image
p         → Previous image
c NAME    → Set character (e.g., "c Asuna")
s STYLE   → Set style (e.g., "s Anime")
x         → Mark as NSFW
safe      → Mark as SFW
skip      → Skip this image
show      → Show current edits
save      → Save edits and exit
quit      → Exit without saving
```

**Example Session**:
```
Command: c Asuna
✅ Character set to: Asuna

Command: safe
✅ Marked as SFW

Command: n
[Next image shown]
```

**Output**: `tags_output_reviewed.json` with corrections

---

### 4. `tagging_pipeline.py` - Full Automation

**What it does**: Runs all 3 steps in sequence

**Usage**:
```bash
python tagging_pipeline.py
```

**Interactive prompts**:
1. Image folder path?
2. Output directory?
3. Use symlinks? (y/n)
4. Run manual review? (y/n)

**Total time**: 2-5 minutes for 100 images (depending on size)

---

## 📊 Storage Comparison

### Scenario: 1000 images, 50MB each (50GB total)

| Approach | Storage Used | Speed | Flexibility |
|----------|--------------|-------|-------------|
| Copy mode | 100GB | Slower (copy time) | Can move originals |
| Symlink mode | 50GB + links | Fast | Need originals in place |
| Hybrid* | 50GB | Fast | Best of both |

*Hybrid: Keep originals on D:, organize links on D:, backup to cloud

---

## 🔍 Tag Categories

### Character Tags
```
asuna, rem, sailor_moon, saber, ...
```
Used for: Character identification, filtering by character

### Style Tags
```
anime, manga, digital_art, oil_painting, watercolor, ...
```
Used for: Finding images by art style

### NSFW Tags
```
nsfw, safe, questionable, ...
```
Confidence scores: 0-1 (0=SFW, 1=NSFW)

### General Tags
```
1girl, 1boy, indoors, outdoors, dress, glasses, ...
```
Used for: Fine-grained filtering and description

---

## ⚙️ Configuration

### Confidence Threshold
By default: tags with >35% confidence are included

To adjust:
```python
# Edit wd14_tagger_runner.py
threshold = 0.50  # Only tags with 50%+ confidence
```

### Output Format
Tags are saved as tuples:
```python
(tag_name, confidence_score)  # e.g., ("asuna", 0.95)
```

---

## 🆘 Troubleshooting

### Issue: "Model not found"
**Solution**: Run `bash install_tagging_deps.sh` first

### Issue: "Image not found" during organization
**Solution**: Check file paths are correct, images still exist

### Issue: Slow processing
**Solution**: This is normal on CPU. Models are optimized but run locally. ~1-5 sec per image is typical.

### Issue: Wrong character detected
**Solution**: Use `tag_review_tool.py` to manually correct. AI isn't perfect!

### Issue: Symlinks not working (Windows)
**Solution**: Run as Administrator, or use copy mode instead

### Issue: Out of disk space
**Solution**: 
- Use symlink mode instead of copy
- Delete originals after verifying organization
- Stream process smaller batches

---

## 💡 Best Practices

1. **Always run manual review** - AI is ~85-90% accurate, worth checking
2. **Start with a small test** - Try 10-20 images first
3. **Backup before organizing** - Use copy mode if you have space
4. **Verify organization** - Check a few folders manually before bulk import
5. **Keep D: drive as primary** - All operations read from D: first
6. **Use consistent naming** - Character names matter for database

---

## 🔗 Next Steps

### After Tagging:
1. Review organized folder structure
2. Manually move any misfiled images
3. Use `bulk_import_example.py` to import into database
4. Verify in Supabase dashboard

### Database Import:
```python
from bulk_import_example import bulk_import_from_folder

manager = ImageDatabaseManager(**db_config)

# Import from organized structure
bulk_import_from_folder(
    manager,
    folder_path="D:/organized_images",
    # Characters/styles extracted from folder names
)
```

---

## 📚 Advanced Usage

### Custom Folder Structure
Edit `folder_organizer.py` `create_folder_structure()` method:
```python
def create_folder_structure(self, image_path, tags):
    # Customize logic here
    # Return desired folder path
```

### Batch Processing
Process multiple folders:
```bash
for folder in D:/batch_1 D:/batch_2 D:/batch_3; do
  python tagging_pipeline.py "$folder"
done
```

### Export Tags to CSV
```python
import csv, json

with open('tags.json') as f:
    data = json.load(f)

with open('tags.csv', 'w') as f:
    writer = csv.writer(f)
    writer.writerow(['Image', 'Character', 'Style', 'NSFW'])
    for img, tags in data.items():
        char = tags['characters'][0][0] if tags['characters'] else 'Unknown'
        style = tags['styles'][0][0] if tags['styles'] else 'General'
        nsfw = 'Yes' if any(t[1] > 0.5 for t in tags['nsfw']) else 'No'
        writer.writerow([img, char, style, nsfw])
```

---

## 📞 Support

- Check logs in console output
- Review individual image tags in JSON
- Test with small batches first
- Keep originals until confident in results

