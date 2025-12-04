#!/usr/bin/env python3
"""
Image Database Manager for StableDiffussion_Images
Helps manage images, characters, styles, and tags
"""

import psycopg2
from psycopg2.extras import RealDictCursor
from uuid import UUID
from datetime import datetime
import json

class ImageDatabaseManager:
    def __init__(self, host, database, user, password, port=5432):
        """Initialize database connection"""
        self.conn = psycopg2.connect(
            host=host,
            database=database,
            user=user,
            password=password,
            port=port
        )
        self.cursor = self.conn.cursor(cursor_factory=RealDictCursor)
    
    def close(self):
        """Close database connection"""
        self.cursor.close()
        self.conn.close()
    
    # ===== CHARACTER OPERATIONS =====
    def add_character(self, name, description=""):
        """Add a new character"""
        try:
            self.cursor.execute(
                "INSERT INTO characters (name, description) VALUES (%s, %s) RETURNING id",
                (name, description)
            )
            char_id = self.cursor.fetchone()['id']
            self.conn.commit()
            print(f"✅ Added character: {name}")
            return char_id
        except psycopg2.IntegrityError:
            self.conn.rollback()
            print(f"⚠️ Character '{name}' already exists")
            return None
    
    def get_character_by_name(self, name):
        """Get character ID by name"""
        self.cursor.execute("SELECT id FROM characters WHERE name = %s", (name,))
        result = self.cursor.fetchone()
        return result['id'] if result else None
    
    # ===== STYLE OPERATIONS =====
    def add_style(self, name, description=""):
        """Add a new style"""
        try:
            self.cursor.execute(
                "INSERT INTO styles (name, description) VALUES (%s, %s) RETURNING id",
                (name, description)
            )
            style_id = self.cursor.fetchone()['id']
            self.conn.commit()
            print(f"✅ Added style: {name}")
            return style_id
        except psycopg2.IntegrityError:
            self.conn.rollback()
            print(f"⚠️ Style '{name}' already exists")
            return None
    
    def get_style_by_name(self, name):
        """Get style ID by name"""
        self.cursor.execute("SELECT id FROM styles WHERE name = %s", (name,))
        result = self.cursor.fetchone()
        return result['id'] if result else None
    
    # ===== TAG OPERATIONS =====
    def add_tag(self, name, category=""):
        """Add a new tag"""
        try:
            self.cursor.execute(
                "INSERT INTO tags (name, category) VALUES (%s, %s) RETURNING id",
                (name, category)
            )
            tag_id = self.cursor.fetchone()['id']
            self.conn.commit()
            print(f"✅ Added tag: {name}")
            return tag_id
        except psycopg2.IntegrityError:
            self.conn.rollback()
            print(f"⚠️ Tag '{name}' already exists")
            return None
    
    def get_tag_by_name(self, name):
        """Get tag ID by name"""
        self.cursor.execute("SELECT id FROM tags WHERE name = %s", (name,))
        result = self.cursor.fetchone()
        return result['id'] if result else None
    
    # ===== ML MODEL OPERATIONS =====
    def add_model(self, name, model_type, version="", description=""):
        """Add a new ML model"""
        try:
            self.cursor.execute(
                "INSERT INTO ml_models (name, model_type, version, description) VALUES (%s, %s, %s, %s) RETURNING id",
                (name, model_type, version, description)
            )
            model_id = self.cursor.fetchone()['id']
            self.conn.commit()
            print(f"✅ Added model: {name}")
            return model_id
        except psycopg2.IntegrityError:
            self.conn.rollback()
            print(f"⚠️ Model '{name}' already exists")
            return None
    
    def get_model_by_name(self, name):
        """Get model ID by name"""
        self.cursor.execute("SELECT id FROM ml_models WHERE name = %s", (name,))
        result = self.cursor.fetchone()
        return result['id'] if result else None
    
    # ===== IMAGE OPERATIONS =====
    def add_image(self, filename, file_path="", url=""):
        """Add a new image"""
        self.cursor.execute(
            "INSERT INTO images (filename, file_path, url) VALUES (%s, %s, %s) RETURNING id",
            (filename, file_path, url)
        )
        img_id = self.cursor.fetchone()['id']
        self.conn.commit()
        print(f"✅ Added image: {filename}")
        return img_id
    
    def tag_image_with_character(self, image_id, character_name, confidence=1.0):
        """Link image to a character"""
        char_id = self.get_character_by_name(character_name)
        if not char_id:
            print(f"❌ Character '{character_name}' not found")
            return False
        
        try:
            self.cursor.execute(
                "INSERT INTO image_characters (image_id, character_id, confidence) VALUES (%s, %s, %s)",
                (image_id, char_id, confidence)
            )
            self.conn.commit()
            print(f"✅ Linked image to character: {character_name}")
            return True
        except psycopg2.IntegrityError:
            self.conn.rollback()
            print(f"⚠️ Image already tagged with {character_name}")
            return False
    
    def tag_image_with_style(self, image_id, style_name, confidence=1.0):
        """Link image to a style"""
        style_id = self.get_style_by_name(style_name)
        if not style_id:
            print(f"❌ Style '{style_name}' not found")
            return False
        
        try:
            self.cursor.execute(
                "INSERT INTO image_styles (image_id, style_id, confidence) VALUES (%s, %s, %s)",
                (image_id, style_id, confidence)
            )
            self.conn.commit()
            print(f"✅ Linked image to style: {style_name}")
            return True
        except psycopg2.IntegrityError:
            self.conn.rollback()
            print(f"⚠️ Image already tagged with {style_name}")
            return False
    
    def tag_image_with_tag(self, image_id, tag_name):
        """Link image to a tag"""
        tag_id = self.get_tag_by_name(tag_name)
        if not tag_id:
            print(f"❌ Tag '{tag_name}' not found")
            return False
        
        try:
            self.cursor.execute(
                "INSERT INTO image_tags (image_id, tag_id) VALUES (%s, %s)",
                (image_id, tag_id)
            )
            self.conn.commit()
            print(f"✅ Tagged image with: {tag_name}")
            return True
        except psycopg2.IntegrityError:
            self.conn.rollback()
            print(f"⚠️ Image already has tag: {tag_name}")
            return False
    
    def record_model_analysis(self, image_id, model_name, nsfw_score=None, nsfw_classification="", analysis_data=None):
        """Record ML model analysis for an image"""
        model_id = self.get_model_by_name(model_name)
        if not model_id:
            print(f"❌ Model '{model_name}' not found")
            return False
        
        try:
            self.cursor.execute(
                """INSERT INTO image_model_analyses 
                   (image_id, model_id, nsfw_score, nsfw_classification, analysis_data)
                   VALUES (%s, %s, %s, %s, %s)""",
                (image_id, model_id, nsfw_score, nsfw_classification, 
                 json.dumps(analysis_data) if analysis_data else None)
            )
            self.conn.commit()
            print(f"✅ Recorded analysis from model: {model_name}")
            return True
        except Exception as e:
            self.conn.rollback()
            print(f"❌ Error recording analysis: {e}")
            return False
    
    # ===== QUERY OPERATIONS =====
    def get_all_images(self):
        """Get all images with metadata"""
        self.cursor.execute("SELECT * FROM image_with_metadata ORDER BY upload_date DESC")
        return self.cursor.fetchall()
    
    def search_by_character(self, character_name):
        """Get all images with a specific character"""
        self.cursor.execute("""
            SELECT i.* FROM images i
            JOIN image_characters ic ON i.id = ic.image_id
            JOIN characters c ON ic.character_id = c.id
            WHERE c.name = %s
            ORDER BY i.upload_date DESC
        """, (character_name,))
        return self.cursor.fetchall()
    
    def search_by_style(self, style_name):
        """Get all images with a specific style"""
        self.cursor.execute("""
            SELECT i.* FROM images i
            JOIN image_styles ist ON i.id = ist.image_id
            JOIN styles s ON ist.style_id = s.id
            WHERE s.name = %s
            ORDER BY i.upload_date DESC
        """, (style_name,))
        return self.cursor.fetchall()
    
    def search_by_tag(self, tag_name):
        """Get all images with a specific tag"""
        self.cursor.execute("""
            SELECT i.* FROM images i
            JOIN image_tags it ON i.id = it.image_id
            JOIN tags t ON it.tag_id = t.id
            WHERE t.name = %s
            ORDER BY i.upload_date DESC
        """, (tag_name,))
        return self.cursor.fetchall()
    
    def get_nsfw_images(self, min_score=0.5):
        """Get images flagged as NSFW"""
        self.cursor.execute("""
            SELECT * FROM nsfw_analysis
            WHERE nsfw_score >= %s
            ORDER BY nsfw_score DESC
        """, (min_score,))
        return self.cursor.fetchall()
    
    def search_by_character_and_style(self, character_name, style_name):
        """Get images matching both character and style"""
        self.cursor.execute("""
            SELECT i.* FROM images i
            JOIN image_characters ic ON i.id = ic.image_id
            JOIN characters c ON ic.character_id = c.id
            JOIN image_styles ist ON i.id = ist.image_id
            JOIN styles s ON ist.style_id = s.id
            WHERE c.name = %s AND s.name = %s
            ORDER BY i.upload_date DESC
        """, (character_name, style_name))
        return self.cursor.fetchall()


# Example usage
if __name__ == "__main__":
    # Connection settings - REPLACE WITH YOUR DETAILS
    db_config = {
        'host': 'your-project.db.supabase.co',
        'database': 'postgres',
        'user': 'postgres',
        'password': 'your-password'
    }
    
    try:
        # Initialize manager
        manager = ImageDatabaseManager(**db_config)
        
        # Add some data
        manager.add_character("Asuna", "Sword Art Online protagonist")
        manager.add_style("Anime", "Japanese animation style")
        manager.add_tag("NSFW", "content-rating")
        manager.add_model("YOLOv8", "object_detection", "8.0")
        
        # Add an image
        img_id = manager.add_image("my_image.png", "/path/to/image")
        
        # Tag the image
        manager.tag_image_with_character(img_id, "Asuna")
        manager.tag_image_with_style(img_id, "Anime")
        manager.tag_image_with_tag(img_id, "NSFW")
        
        # Record model analysis
        manager.record_model_analysis(img_id, "YOLOv8", nsfw_score=0.8, nsfw_classification="NSFW")
        
        # Query
        print("\n📸 All images:")
        for img in manager.get_all_images():
            print(f"  {img['filename']}: {img['characters']}")
        
        manager.close()
        
    except Exception as e:
        print(f"❌ Error: {e}")
