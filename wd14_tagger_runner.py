#!/usr/bin/env python3
"""
wd14-Tagger Integration Script
Scans images and generates Danbooru-style tags using wd14-tagger model
"""

import os
import json
from pathlib import Path
from PIL import Image
import numpy as np
from tqdm import tqdm
from typing import Dict, List, Tuple
import onnxruntime as rt

class WD14Tagger:
    """wd14-tagger for Danbooru tag generation"""
    
    def __init__(self, model_path="./models/wd14-tagger"):
        """Initialize the tagger with model"""
        self.model_path = Path(model_path)
        
        if not self.model_path.exists():
            raise FileNotFoundError(
                f"Model not found at {model_path}\n"
                "Run: python install_tagging_deps.sh first"
            )
        
        # Load ONNX model
        model_file = self.model_path / "model.onnx"
        if not model_file.exists():
            raise FileNotFoundError(f"Model file not found: {model_file}")
        
        self.sess = rt.InferenceSession(str(model_file))
        
        # Load tag names
        tags_file = self.model_path / "selected_tags.csv"
        self.tags = self._load_tags(tags_file)
        
        print(f"✅ wd14-tagger loaded ({len(self.tags)} tags available)")
    
    def _load_tags(self, tags_file):
        """Load tag names from CSV"""
        tags = []
        if tags_file.exists():
            with open(tags_file, 'r', encoding='utf-8') as f:
                for line in f:
                    tag = line.strip().split(',')[0]
                    if tag:
                        tags.append(tag)
        return tags
    
    def _preprocess_image(self, image_path, target_size=448):
        """Preprocess image for model input"""
        img = Image.open(image_path).convert('RGB')
        
        # Resize maintaining aspect ratio
        img.thumbnail((target_size, target_size), Image.Resampling.LANCZOS)
        
        # Create square canvas
        canvas = Image.new('RGB', (target_size, target_size), (255, 255, 255))
        offset = ((target_size - img.width) // 2, (target_size - img.height) // 2)
        canvas.paste(img, offset)
        
        # Normalize
        img_array = np.array(canvas).astype(np.float32) / 255.0
        img_array = np.transpose(img_array, (2, 0, 1))
        img_array = np.expand_dims(img_array, 0)
        
        return img_array
    
    def tag_image(self, image_path: str, threshold: float = 0.35) -> Dict:
        """
        Tag a single image
        
        Args:
            image_path: Path to image file
            threshold: Confidence threshold for tags (0-1)
        
        Returns:
            Dict with tags and confidences
        """
        try:
            # Preprocess
            img_array = self._preprocess_image(image_path)
            
            # Predict
            input_name = self.sess.get_inputs()[0].name
            output_name = self.sess.get_outputs()[0].name
            pred = self.sess.run([output_name], {input_name: img_array})[0]
            
            # Process results
            scores = pred[0]
            
            # Separate tags by category (first 4 are general)
            general_tags = []
            character_tags = []
            style_tags = []
            nsfw_tags = []
            
            for i, score in enumerate(scores):
                if i < len(self.tags):
                    tag = self.tags[i]
                    confidence = float(score)
                    
                    if confidence >= threshold:
                        # Categorize tags
                        if any(x in tag.lower() for x in ['rating:', 'nsfw', 'safe']):
                            nsfw_tags.append((tag, confidence))
                        elif any(x in tag.lower() for x in ['style', 'art', 'drawing']):
                            style_tags.append((tag, confidence))
                        elif any(x in tag.lower() for x in ['girl', 'boy', 'character']):
                            character_tags.append((tag, confidence))
                        else:
                            general_tags.append((tag, confidence))
            
            return {
                'general': sorted(general_tags, key=lambda x: x[1], reverse=True),
                'characters': sorted(character_tags, key=lambda x: x[1], reverse=True),
                'styles': sorted(style_tags, key=lambda x: x[1], reverse=True),
                'nsfw': sorted(nsfw_tags, key=lambda x: x[1], reverse=True),
                'all_tags': sorted(
                    general_tags + character_tags + style_tags + nsfw_tags,
                    key=lambda x: x[1],
                    reverse=True
                )
            }
        
        except Exception as e:
            print(f"❌ Error tagging {image_path}: {e}")
            return None
    
    def tag_folder(self, folder_path: str, output_json: str = None, 
                   threshold: float = 0.35) -> Dict[str, Dict]:
        """
        Tag all images in a folder
        
        Args:
            folder_path: Path to folder containing images
            output_json: Optional path to save results as JSON
            threshold: Confidence threshold for tags
        
        Returns:
            Dict with results for all images
        """
        folder = Path(folder_path)
        if not folder.exists():
            raise FileNotFoundError(f"Folder not found: {folder_path}")
        
        image_extensions = {'.png', '.jpg', '.jpeg', '.gif', '.webp', '.bmp'}
        image_files = [f for f in folder.rglob('*') 
                      if f.suffix.lower() in image_extensions]
        
        results = {}
        
        print(f"\n🔍 Scanning {len(image_files)} images in {folder_path}")
        print(f"⏳ This may take several minutes...\n")
        
        for image_file in tqdm(image_files, desc="Tagging images"):
            tags = self.tag_image(str(image_file), threshold)
            if tags:
                results[str(image_file)] = tags
        
        # Save results
        if output_json:
            output_path = Path(output_json)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Convert for JSON serialization
            json_results = {}
            for img_path, tags_data in results.items():
                json_results[img_path] = {
                    'general': [(tag, float(conf)) for tag, conf in tags_data['general']],
                    'characters': [(tag, float(conf)) for tag, conf in tags_data['characters']],
                    'styles': [(tag, float(conf)) for tag, conf in tags_data['styles']],
                    'nsfw': [(tag, float(conf)) for tag, conf in tags_data['nsfw']],
                }
            
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(json_results, f, indent=2, ensure_ascii=False)
            
            print(f"\n✅ Results saved to: {output_json}")
        
        return results


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python wd14_tagger_runner.py <image_folder> [output.json]")
        print("\nExample:")
        print("  python wd14_tagger_runner.py 'D:/My_Images' 'tags_output.json'")
        sys.exit(1)
    
    folder = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    try:
        tagger = WD14Tagger()
        results = tagger.tag_folder(folder, output_file)
        print(f"\n✅ Tagged {len(results)} images successfully!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)
