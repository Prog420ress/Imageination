# StableDiffussion_Images Database Setup

## Project Details
- **Project ID**: aftnmdoxunjrjgjahqwy
- **Name**: StableDiffussion_Images
- **Region**: us-east-1
- **Status**: ACTIVE_HEALTHY

## Next Steps

### Step 1: Access Your Supabase Project
1. Go to [https://supabase.com/dashboard](https://supabase.com/dashboard)
2. Select your organization "Prog420ress Labs"
3. Click on the project "StableDiffussion_Images"

### Step 2: Run the SQL Setup Script
1. In the Supabase dashboard, go to **SQL Editor**
2. Click **New Query**
3. Copy and paste the contents of `setup_image_db.sql` into the editor
4. Click **Run** (or press Ctrl+Enter)

This will create:
- **images** table - stores image metadata
- **characters** table - character names and descriptions
- **styles** table - art styles (anime, oil painting, etc.)
- **tags** table - general tags for categorization
- **ml_models** table - ML model information
- **Junction tables** - connecting images to characters, styles, tags, and models
- **Views** - useful pre-built queries

### Step 3: Schema Overview

#### Core Tables:
- **images**: Image files with metadata (filename, path, upload date)
- **characters**: Character names (e.g., "Asuna", "Rem")
- **styles**: Art styles (e.g., "anime", "watercolor")
- **tags**: General tags (e.g., "NSFW", "portrait")
- **ml_models**: AI models used for analysis

#### Junction Tables (Many-to-Many):
- **image_characters**: Links images to characters with confidence scores
- **image_styles**: Links images to styles with confidence scores
- **image_tags**: Links images to tags
- **image_model_analyses**: Tracks ML analysis + NSFW scores

#### Views:
- **image_with_metadata**: Complete image info with all related data
- **nsfw_analysis**: NSFW classification and scores sorted by risk level

### Step 4: Common Queries

**Get all images with a specific character:**
```sql
SELECT i.* FROM images i
JOIN image_characters ic ON i.id = ic.image_id
JOIN characters c ON ic.character_id = c.id
WHERE c.name = 'Asuna';
```

**Get all NSFW-flagged images:**
```sql
SELECT * FROM nsfw_analysis WHERE nsfw_classification = 'NSFW' 
ORDER BY nsfw_score DESC;
```

**Get images by style and character:**
```sql
SELECT i.* FROM images i
JOIN image_styles ist ON i.id = ist.image_id
JOIN image_characters ic ON i.id = ic.image_id
JOIN styles s ON ist.style_id = s.id
JOIN characters c ON ic.character_id = c.id
WHERE s.name = 'Anime' AND c.name = 'Rem';
```

**Get complete metadata for all images:**
```sql
SELECT * FROM image_with_metadata;
```

### Step 5: Programmatic Access

Get your connection details from Supabase dashboard:
- **Project Settings** → **Database** for connection info
- Use `psycopg2` (Python), `pg` (Node.js), or REST API

### Python Example:
```python
import psycopg2
from psycopg2.extras import RealDictCursor

conn = psycopg2.connect(
    host="your-project.db.supabase.co",
    database="postgres",
    user="postgres",
    password="your-password"
)

cursor = conn.cursor(cursor_factory=RealDictCursor)
cursor.execute("SELECT * FROM image_with_metadata;")

for row in cursor.fetchall():
    print(f"{row['filename']}: {row['characters']}")

cursor.close()
conn.close()
```

---

**Next**: Copy the SQL from `setup_image_db.sql` and run it in Supabase SQL Editor.
