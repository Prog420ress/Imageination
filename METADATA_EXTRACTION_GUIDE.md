# 🔧 LoRA & Metadata Extraction Guide

## Overview

Extract generation metadata from your SD/ComfyUI images:
- **LoRA models** used in generation
- **Checkpoints** (diffusion models)
- **Embeddings** (textual inversions)
- **VAE models**
- **Generation settings** (seed, steps, CFG, sampler)
- **Prompts** (positive and negative)

This metadata is automatically saved by ComfyUI and SD-WebUI-Forge in image files.

---

## 🚀 Quick Start

### Step 1: Extract Metadata
```bash
python extract_image_metadata.py "D:/My_Images" image_metadata.json
```

This scans all images and extracts:
- LoRA models used
- Checkpoints/diffusion models
- Embeddings
- VAE models
- Generation settings
- Prompts

Output: `image_metadata.json` with all metadata

### Step 2: Tag with AI (as before)
```bash
python wd14_tagger_runner.py "D:/My_Images" ai_tags.json
```

Output: `ai_tags.json` with character/style/NSFW tags

### Step 3: Organize with Metadata
```bash
python tagging_with_metadata.py image_metadata.json ai_tags.json "D:/organized_with_metadata" --symlink
```

Creates folder structure:
```
organized_with_metadata/
├── Asuna/
│   ├── Anime/
│   │   ├── dreambooth_asuna_v2/
│   │   │   ├── sdxl_turbo/
│   │   │   │   ├── SFW/
│   │   │   │   │   └── image.png
│   │   │   │   └── NSFW/
```

### Step 4: Import to Enhanced Database
```bash
# First, run updated schema
# setup_image_db_v3_with_metadata.sql

# Then import with metadata
python bulk_import_with_metadata.py
```

---

## 📊 What Gets Extracted

### From ComfyUI Workflow (JSON metadata)
- LoRA nodes with names and paths
- Checkpoint loading nodes
- VAE models
- Embedding nodes
- Sampler configurations

Example metadata extracted:
```json
{
  "checkpoints": ["sd_xl_turbo.safetensors"],
  "loras": ["dreambooth_asuna_v2.safetensors", "outfit_style_v1.safetensors"],
  "vae": ["sdxl_vae.safetensors"],
  "embeddings": ["easynegative.pt"],
  "samplers": ["DPM++ 2M Karras"],
  "seed": "12345",
  "steps": 20,
  "cfg_scale": 7.5
}
```

### From SD-WebUI Parameters (Text format)
```
Positive: masterpiece, detailed, (asuna:1.1), anime
Negative: low quality, blurry, (bad anatomy:0.8)
Steps: 20, Sampler: DPM++ 2M Karras, CFG scale: 7.5, Seed: 12345
Model: sd_xl_turbo, VAE: sdxl_vae
LoRA: dreambooth_asuna_v2 (0.8), outfit_style_v1 (0.5)
```

---

## 🎯 File-by-File Guide

### `extract_image_metadata.py`

**Purpose**: Extract metadata from image files

**Usage**:
```bash
# Single image
python extract_image_metadata.py image.png

# Folder to JSON
python extract_image_metadata.py "D:/My_Images" output.json

# Print to console
python extract_image_metadata.py image.png | more
```

**Output**: JSON with all metadata for each image

**Supported Formats**:
- ComfyUI (workflow JSON)
- SD-WebUI (parameters text)
- Automatic1111 (parameters text)
- SD-WebUI-Forge (parameters + workflow)

### `tagging_with_metadata.py`

**Purpose**: Organize images using both AI tags AND metadata

**Folder Structure Created**:
```
character/style/lora/checkpoint/nsfw/
```

**Usage**:
```bash
python tagging_with_metadata.py \
  image_metadata.json \
  ai_tags.json \
  "D:/organized_with_metadata" \
  --symlink
```

**Flags**:
- `--symlink`: Use symlinks (default, saves space)
- Remove flag for copy mode

### `setup_image_db_v3_with_metadata.sql`

**New Tables Added**:
- `lora_models` - LoRA model registry
- `checkpoints` - Diffusion model registry
- `embeddings` - Embedding model registry
- `vae_models` - VAE model registry
- `generation_settings` - Seed, steps, CFG, etc.
- `image_loras` - Junction table (images ↔ LoRAs)
- `image_checkpoints` - Junction table (images ↔ checkpoints)
- `image_embeddings` - Junction table (images ↔ embeddings)
- `image_vae` - Junction table (images ↔ VAEs)

**New Views**:
- `image_complete_metadata` - All generation info
- `images_by_lora` - Find by LoRA
- `images_by_checkpoint` - Find by checkpoint
- `generation_pipeline_summary` - Stats on models used

---

## 📋 Workflow Example

### Complete Pipeline (Start to Finish)

```bash
# 1. Extract metadata from all images
python extract_image_metadata.py "D:/My_Images" metadata.json

# 2. Run AI tagging (character/style detection)
python wd14_tagger_runner.py "D:/My_Images" ai_tags.json

# 3. Organize with BOTH metadata and AI tags
python tagging_with_metadata.py metadata.json ai_tags.json "D:/organized" --symlink

# 4. Verify the organization
ls -la "D:/organized"  # Browse folder structure

# 5. Update database schema
# (Run setup_image_db_v3_with_metadata.sql in Supabase)

# 6. Import to database
python bulk_import_with_metadata.py
```

### Result

Folder structure like:
```
organized_images/
├── Asuna/
│   └── Anime/
│       ├── dreambooth_asuna_v2/
│       │   └── sd_xl_turbo/
│       │       ├── SFW/
│       │       │   ├── image_001.png → D:/My_Images/...
│       │       │   ├── image_002.png → D:/My_Images/...
│       │       └── NSFW/
│       └── officialmodel_asuna/
│           └── deliberate_v3/
├── Rem/
└── Unknown/
```

---

## 🔍 Querying Metadata in Database

### Find images by LoRA
```sql
SELECT * FROM images_by_lora WHERE lora_name = 'dreambooth_asuna_v2';
```

### Find images by checkpoint
```sql
SELECT * FROM images_by_checkpoint WHERE checkpoint_name = 'sd_xl_turbo';
```

### Get complete generation info
```sql
SELECT * FROM image_complete_metadata 
WHERE filename LIKE '%asuna%';
```

### Pipeline analysis
```sql
SELECT * FROM generation_pipeline_summary
ORDER BY image_count DESC;
```

---

## 💡 Best Practices

1. **Extract before organizing** - Metadata extraction is fast, do it first
2. **Use symlinks** - Saves 50GB disk space vs copying
3. **Keep metadata JSON** - Reference for debugging
4. **Verify folder structure** - Check a few folders manually
5. **Update database schema** - Must use v3 for full functionality
6. **Archive old files** - Back up before organizing

---

## 🆘 Troubleshooting

### Issue: "No metadata found"
**Cause**: Image wasn't generated by ComfyUI/WebUI with metadata saving enabled
**Solution**: Only custom-generated images have metadata. External downloads won't have it.

### Issue: LoRA names are file paths, not clean names
**Solution**: This is normal. The system extracts raw paths, can be cleaned in database.

### Issue: Metadata JSON is huge
**Cause**: Workflow contains base64 image data
**Solution**: Still works fine, just larger file

### Issue: Wrong folder structure
**Cause**: Image has multiple LoRAs/checkpoints, script picks first one
**Solution**: Manually reorganize or adjust folder naming logic

### Issue: "metadata" command not found
**Cause**: PIL/Pillow not installed
**Solution**: `pip install Pillow`

---

## 📊 Metadata Statistics

What you can analyze:
- **Most used LoRAs** - Which LoRAs are used most often
- **Checkpoint popularity** - Which base models generate best results
- **Parameter trends** - Average steps, CFG used per character
- **Generation pipeline** - Which combinations work best

Example query:
```sql
SELECT 
  l.name as lora,
  cp.name as checkpoint,
  COUNT(*) as images_count,
  AVG(gs.steps) as avg_steps,
  AVG(gs.cfg_scale) as avg_cfg
FROM images i
JOIN image_loras il ON i.id = il.image_id
JOIN lora_models l ON il.lora_id = l.id
JOIN image_checkpoints ick ON i.id = ick.image_id
JOIN checkpoints cp ON ick.checkpoint_id = cp.id
JOIN generation_settings gs ON i.id = gs.image_id
GROUP BY l.name, cp.name
ORDER BY images_count DESC;
```

---

## 🚀 Next Steps

1. Run `extract_image_metadata.py` on your library
2. Run `tagging_with_metadata.py` to organize
3. Update database with `setup_image_db_v3_with_metadata.sql`
4. Start querying generation metadata!

---

## 📞 Support

Check individual script docstrings for detailed options.

