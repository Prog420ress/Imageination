# 🔌 Multi-API Sync Guide - CivitAI, HuggingFace, TensorArt

Enrich your image metadata with information from CivitAI, HuggingFace, and TensorArt APIs.

---

## 🚀 Quick Start

### 1. Get API Keys

**CivitAI:**
- Visit: https://civitai.com/user/account
- Copy your API key
- No billing required

**HuggingFace:**
- Visit: https://huggingface.co/settings/tokens
- Create new token (read-only is fine)
- Free tier available

**TensorArt:**
- Visit: https://www.tensorart.io/account/api-keys
- Generate API key
- Check pricing

### 2. Configure API Keys

Edit `api_config.json`:

```json
{
  "apis": {
    "civitai": {
      "api_key": "YOUR_CIVITAI_API_KEY_HERE",
      "enabled": true
    },
    "huggingface": {
      "api_key": "YOUR_HUGGINGFACE_TOKEN_HERE",
      "enabled": true
    },
    "tensorart": {
      "api_key": "YOUR_TENSORART_API_KEY_HERE",
      "enabled": true
    }
  }
}
```

### 3. Sync Your Models

```bash
python unified_api_sync.py image_metadata.json api_config.json ./synced
```

This will:
1. Read your extracted image metadata
2. Query all enabled APIs
3. Enrich with creator info, ratings, download counts
4. Merge results intelligently
5. Save to `synced_metadata/combined_metadata.json`

---

## 📊 What Gets Synced

### From CivitAI

**For each LoRA/Checkpoint:**
- Model name and description
- Creator username & profile link
- Rating (1-5 stars)
- Download count
- Favorite count
- NSFW status
- Tags
- Version info
- Training status
- Base model used
- File download URLs

**Example:**
```json
{
  "name": "Asuna DreamBooth",
  "creator": "username",
  "creator_url": "https://civitai.com/user/username",
  "rating": 4.8,
  "rating_count": 1250,
  "download_count": 45000,
  "favorite_count": 3200,
  "civitai_url": "https://civitai.com/models/12345",
  "tags": ["anime", "character", "girl"],
  "versions": [
    {
      "name": "v2",
      "base_model": "SD 1.5",
      "files": [
        {
          "name": "asuna_v2.safetensors",
          "size_kb": 153600,
          "download_url": "..."
        }
      ]
    }
  ]
}
```

### From HuggingFace

**For each model:**
- Repository ID
- Description
- Author
- Likes count
- Downloads count
- HF Hub link
- Tags
- Library (diffusers, etc.)
- Last modified date
- Privacy status

### From TensorArt

**For each model:**
- Model ID
- Name & description
- Creator
- Rating
- Usage count
- TensorArt link
- Tags

---

## 🎯 Individual Scripts

### `civitai_sync.py`

Sync from CivitAI only.

**Usage:**
```bash
python civitai_sync.py "YOUR_API_KEY" image_metadata.json civitai_enriched.json
```

**What it does:**
- Searches for each LoRA, checkpoint, embedding in your images
- Fetches detailed info from CivitAI
- Caches results (fast on repeat runs)
- Extracts creator, ratings, downloads, etc.

**Caching:**
- Stores results in `./civitai_cache/`
- Reuses data for 30 days
- No re-querying if already cached

### `huggingface_sync.py`

Sync from HuggingFace Hub.

**Usage:**
```bash
python huggingface_sync.py YOUR_HF_TOKEN model_names.json hf_enriched.json
```

Or for TensorArt:
```bash
python huggingface_sync.py tensorart YOUR_TA_TOKEN model_names.json ta_enriched.json
```

### `unified_api_sync.py`

Orchestrate syncing from all APIs at once.

**Usage:**
```bash
python unified_api_sync.py image_metadata.json api_config.json ./synced
```

**Features:**
- Reads config from `api_config.json`
- Syncs from all enabled APIs
- Merges results intelligently
- Saves combined metadata
- Ready for database import

---

## 💡 Metadata Enrichment Options

In `api_config.json`, customize what gets included:

```json
{
  "metadata_enrichment": {
    "include_creator": true,
    "include_ratings": true,
    "include_download_stats": true,
    "include_github_links": true,
    "include_tags": true,
    "include_documentation": false
  }
}
```

**include_creator**: Creator name and profile links  
**include_ratings**: Star ratings and review counts  
**include_download_stats**: Download/like/favorite counts  
**include_github_links**: GitHub repository URLs  
**include_tags**: Model tags and categories  
**include_documentation**: Full documentation (verbose)  

---

## 📋 Complete Workflow

### Step 1: Setup
```bash
# 1. Get API keys from CivitAI, HuggingFace, TensorArt
# 2. Edit api_config.json with your keys
```

### Step 2: Extract & Enrich
```bash
# Extract image metadata
python extract_image_metadata.py "D:/My_Images" metadata.json

# Sync with CivitAI/HF/TensorArt
python unified_api_sync.py metadata.json api_config.json ./synced
```

### Step 3: Enhanced Database
```bash
# Update database with enriched metadata
# Run: setup_image_db_v4_with_api_sync.sql (to be created)

# Import combined metadata
python import_api_metadata.py synced/combined_metadata.json
```

### Step 4: Query Results
```sql
-- Find top-rated LoRAs
SELECT name, creator, rating, download_count 
FROM lora_models 
ORDER BY rating DESC;

-- Find models by creator
SELECT * FROM lora_models WHERE creator = 'creator_name';

-- Track which CivitAI models you're using
SELECT l.name, l.creator, COUNT(*) as used_count
FROM image_loras il
JOIN lora_models l ON il.lora_id = l.id
GROUP BY l.name, l.creator
ORDER BY used_count DESC;
```

---

## 🔄 Auto-Sync Setup

### Windows Task Scheduler

1. Create `sync_script.bat`:
```batch
@echo off
cd C:\path\to\project
python unified_api_sync.py metadata.json api_config.json ./synced
REM Optional: Import to database
python import_api_metadata.py synced/combined_metadata.json
```

2. Create scheduled task:
- Action: Run `sync_script.bat`
- Trigger: Daily at 3 AM
- Run with highest privileges

### Linux/Mac Cron

```bash
# Add to crontab
0 3 * * * cd ~/project && python unified_api_sync.py metadata.json api_config.json ./synced
```

---

## 💾 API Rate Limits

Default rate limits (requests per second):
- **CivitAI**: 0.5 (configurable)
- **HuggingFace**: 0.3 (generous free tier)
- **TensorArt**: 0.5 (depends on plan)

Adjust in `api_config.json`:
```json
{
  "apis": {
    "civitai": {
      "rate_limit": 0.5
    }
  }
}
```

Lower = slower but safer. Use lower values for free tier.

---

## 📊 Caching Strategy

All syncs are cached:
- **Location**: `./civitai_cache/`, `./hf_cache/`, `./tensorart_cache/`
- **Duration**: 30 days (configurable)
- **Benefit**: Repeating syncs are instant

Clear cache if needed:
```bash
rm -rf ./civitai_cache ./hf_cache ./tensorart_cache
```

---

## 🆘 Troubleshooting

### "API key not configured"
```
Edit api_config.json and replace:
"YOUR_CIVITAI_API_KEY_HERE" → your actual key
```

### "Model not found on CivitAI"
- Model might use different name
- Might not be on CivitAI
- Try searching manually: https://civitai.com

### "Rate limit exceeded"
- Lower the `rate_limit` value in config
- Wait and retry (requests are cached)
- Use API key for higher limits

### "Connection timeout"
- Check internet connection
- Try again later
- CivitAI/HF might be down

---

## 🚀 Advanced Usage

### Custom Metadata Merging

Edit `unified_api_sync.py` `_merge_metadata_sources()`:

```python
def _merge_metadata_sources(self, civitai_data, hf_data, ta_data):
    # Your custom merge logic here
    # Priority: CivitAI > HF > TensorArt (default)
    # Change as needed
```

### Selective Sync

Only sync specific sources:

```json
{
  "apis": {
    "civitai": {"enabled": true},
    "huggingface": {"enabled": false},
    "tensorart": {"enabled": false}
  }
}
```

### Custom Fields

Add fields to metadata enrichment:

```python
# In enrich_model_metadata():
enriched['custom_field'] = model_info.get('custom_value')
```

---

## 📊 Querying Combined Metadata

After sync, query with Python:

```python
import json

with open('synced/combined_metadata.json') as f:
    metadata = json.load(f)

# Find best-rated LoRA
top_loras = sorted(
    metadata['merged'].items(),
    key=lambda x: x[1]['civitai']['rating'] or 0,
    reverse=True
)[:10]

for name, data in top_loras:
    cv = data['civitai']
    print(f"{name}: ⭐ {cv['rating']} ({cv['download_count']} downloads)")
```

---

## ✨ Next Steps

1. Get API keys from CivitAI, HuggingFace, TensorArt
2. Edit `api_config.json` with your keys
3. Run `python unified_api_sync.py image_metadata.json`
4. Check `synced/combined_metadata.json`
5. Import enriched data to database

Your LoRAs and checkpoints now have full attribution and metadata! 🎉

