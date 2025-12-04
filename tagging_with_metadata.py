#!/usr/bin/env python3
"""
Enhanced Tagging System with LoRA/Checkpoint Metadata
Combines wd14 AI tagging with generation metadata
Creates folder structure that includes: character/style/lora/checkpoint/nsfw
"""

import json
from pathlib import Path
from typing import Dict, List
from tqdm import tqdm
from extract_image_metadata import ImageMetadataExtractor

class MetadataAwareOrganizer:
    """Organize images considering LoRAs, checkpoints, and other metadata"""
    
    def __init__(self, base_output_dir: str = "D:/organized_with_metadata"):
        """Initialize"""
        self.base_dir = Path(base_output_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)
        self.extractor = ImageMetadataExtractor()
        
        print(f"📁 Output directory: {self.base_dir}")
    
    def merge_metadata(self, ai_tags: Dict, image_metadata: Dict) -> Dict:
        """
        Merge AI-generated tags with image generation metadata
        
        Args:
            ai_tags: Tags from wd14-tagger
            image_metadata: Metadata extracted from image
        
        Returns:
            Merged metadata dict
        """
        merged = {
            'ai_tags': ai_tags,
            'generation_metadata': {}
        }
        
        # Extract LoRAs from any format
        loras = set()
        for format_name in ['comfyui', 'webui', 'automatic1111', 'forge']:
            key = f'{format_name}_metadata'
            if key in image_metadata and image_metadata[key]:
                loras.update(image_metadata[key].get('loras', []))
        
        # Extract checkpoints
        checkpoints = set()
        for format_name in ['comfyui', 'webui', 'automatic1111', 'forge']:
            key = f'{format_name}_metadata'
            if key in image_metadata and image_metadata[key]:
                checkpoints.update(image_metadata[key].get('checkpoints', []))
        
        # Extract VAE
        vaes = set()
        for format_name in ['comfyui', 'webui', 'automatic1111', 'forge']:
            key = f'{format_name}_metadata'
            if key in image_metadata and image_metadata[key]:
                vaes.update(image_metadata[key].get('vae', []))
        
        # Extract embeddings
        embeddings = set()
        for format_name in ['comfyui', 'webui', 'automatic1111', 'forge']:
            key = f'{format_name}_metadata'
            if key in image_metadata and image_metadata[key]:
                embeddings.update(image_metadata[key].get('embeddings', []))
        
        merged['generation_metadata'] = {
            'loras': list(loras),
            'checkpoints': list(checkpoints),
            'vae': list(vaes),
            'embeddings': list(embeddings)
        }
        
        return merged
    
    def create_metadata_folder_structure(self, image_path: str, merged_metadata: Dict) -> str:
        """
        Create folder structure including metadata
        Structure: character/style/lora/checkpoint/nsfw
        
        Args:
            image_path: Path to image file
            merged_metadata: Merged metadata dict
        
        Returns:
            Destination folder path
        """
        # Get AI tags
        ai_tags = merged_metadata.get('ai_tags', {})
        character = "unknown"
        if ai_tags.get('characters'):
            character = ai_tags['characters'][0][0].replace(':', '_').replace(' ', '_')
        
        style = "general"
        if ai_tags.get('styles'):
            style = ai_tags['styles'][0][0].replace(':', '_').replace(' ', '_')
        
        # NSFW status
        nsfw = "SFW"
        if ai_tags.get('nsfw'):
            for tag, conf in ai_tags['nsfw']:
                if 'nsfw' in tag.lower() and conf > 0.5:
                    nsfw = "NSFW"
                    break
        
        # Get primary LoRA and checkpoint
        gen_meta = merged_metadata.get('generation_metadata', {})
        
        primary_lora = "no_lora"
        if gen_meta.get('loras'):
            # Get just the filename without path/extension
            lora_file = gen_meta['loras'][0]
            primary_lora = Path(lora_file).stem.replace(' ', '_')
        
        primary_checkpoint = "base"
        if gen_meta.get('checkpoints'):
            ckpt_file = gen_meta['checkpoints'][0]
            primary_checkpoint = Path(ckpt_file).stem.replace(' ', '_')
        
        # Create nested folder structure
        folder_path = self.base_dir / character / style / primary_lora / primary_checkpoint / nsfw
        folder_path.mkdir(parents=True, exist_ok=True)
        
        return str(folder_path)
    
    def organize_with_metadata(self, image_metadata_json: str, ai_tags_json: str,
                              symlink_mode: bool = True) -> Dict:
        """
        Organize images using both AI tags and generation metadata
        
        Args:
            image_metadata_json: Output from extract_image_metadata.py
            ai_tags_json: Output from wd14_tagger_runner.py
            symlink_mode: Use symlinks instead of copying
        
        Returns:
            Organization summary
        """
        # Load both metadata sources
        with open(image_metadata_json, 'r', encoding='utf-8') as f:
            image_metadata = json.load(f)
        
        with open(ai_tags_json, 'r', encoding='utf-8') as f:
            ai_tags = json.load(f)
        
        summary = {
            'total': len(ai_tags),
            'organized': 0,
            'failed': 0,
            'by_lora': {},
            'by_checkpoint': {},
            'by_character': {}
        }
        
        print(f"\n📂 Organizing {len(ai_tags)} images with metadata...")
        
        for image_path_str, tags in tqdm(ai_tags.items(), desc="Organizing"):
            try:
                image_path = Path(image_path_str)
                
                if not image_path.exists():
                    summary['failed'] += 1
                    continue
                
                # Get metadata for this image
                image_meta = image_metadata.get(image_path_str, {})
                
                # Merge metadata
                merged = self.merge_metadata(tags, image_meta)
                
                # Create destination folder
                dest_folder = self.create_metadata_folder_structure(image_path_str, merged)
                dest_file = Path(dest_folder) / image_path.name
                
                if dest_file.exists():
                    summary['organized'] += 1
                    continue
                
                # Copy or symlink
                if symlink_mode:
                    try:
                        dest_file.symlink_to(image_path)
                    except OSError:
                        import shutil
                        shutil.copy2(image_path, dest_file)
                else:
                    import shutil
                    shutil.copy2(image_path, dest_file)
                
                summary['organized'] += 1
                
                # Track statistics
                character = tags.get('characters', [('unknown', 0)])[0][0]
                gen_meta = merged.get('generation_metadata', {})
                
                primary_lora = "no_lora"
                if gen_meta.get('loras'):
                    primary_lora = Path(gen_meta['loras'][0]).stem
                
                primary_checkpoint = "base"
                if gen_meta.get('checkpoints'):
                    primary_checkpoint = Path(gen_meta['checkpoints'][0]).stem
                
                summary['by_character'][character] = summary['by_character'].get(character, 0) + 1
                summary['by_lora'][primary_lora] = summary['by_lora'].get(primary_lora, 0) + 1
                summary['by_checkpoint'][primary_checkpoint] = summary['by_checkpoint'].get(primary_checkpoint, 0) + 1
            
            except Exception as e:
                print(f"❌ Error: {e}")
                summary['failed'] += 1
        
        return summary
    
    def print_summary(self, summary: Dict):
        """Print summary"""
        print("\n" + "="*70)
        print("📊 ORGANIZATION WITH METADATA SUMMARY")
        print("="*70)
        print(f"Total images: {summary['total']}")
        print(f"Successfully organized: {summary['organized']}")
        print(f"Failed: {summary['failed']}")
        
        print(f"\n📚 By Character ({len(summary['by_character'])} unique):")
        for char, count in sorted(summary['by_character'].items(), key=lambda x: x[1], reverse=True)[:10]:
            print(f"   {char}: {count}")
        
        print(f"\n🎨 By LoRA ({len(summary['by_lora'])} unique):")
        for lora, count in sorted(summary['by_lora'].items(), key=lambda x: x[1], reverse=True)[:10]:
            print(f"   {lora}: {count}")
        
        print(f"\n🔧 By Checkpoint ({len(summary['by_checkpoint'])} unique):")
        for ckpt, count in sorted(summary['by_checkpoint'].items(), key=lambda x: x[1], reverse=True)[:10]:
            print(f"   {ckpt}: {count}")
        
        print("="*70 + "\n")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 3:
        print("Usage: python tagging_with_metadata.py <image_metadata.json> <ai_tags.json> [output_dir] [--symlink]")
        print("\nExample:")
        print("  python tagging_with_metadata.py image_metadata.json tags_output.json D:/organized_metadata")
        sys.exit(1)
    
    image_meta_json = sys.argv[1]
    ai_tags_json = sys.argv[2]
    output_dir = sys.argv[3] if len(sys.argv) > 3 and not sys.argv[3].startswith('--') else "D:/organized_with_metadata"
    use_symlink = "--symlink" not in sys.argv
    
    try:
        organizer = MetadataAwareOrganizer(output_dir)
        summary = organizer.organize_with_metadata(image_meta_json, ai_tags_json, use_symlink)
        organizer.print_summary(summary)
    
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
