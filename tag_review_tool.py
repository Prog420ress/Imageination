#!/usr/bin/env python3
"""
Manual Tag Review Tool
Interactive tool to review and edit tags before database import
"""

import json
from pathlib import Path
from typing import Dict, List
import sys

class TagReviewTool:
    """Interactive tag review and editing interface"""
    
    def __init__(self, tags_json: str):
        """Initialize reviewer"""
        self.tags_json = Path(tags_json)
        if not self.tags_json.exists():
            raise FileNotFoundError(f"Tags file not found: {tags_json}")
        
        with open(self.tags_json, 'r', encoding='utf-8') as f:
            self.tags_data = json.load(f)
        
        self.images = list(self.tags_data.keys())
        self.current_idx = 0
        self.edits = {}
        self.stats = {
            'reviewed': 0,
            'edited': 0,
            'skipped': 0
        }
    
    def display_image_tags(self, idx: int):
        """Display tags for current image"""
        if idx < 0 or idx >= len(self.images):
            return False
        
        image_path = self.images[idx]
        tags = self.tags_data[image_path]
        
        print("\n" + "="*70)
        print(f"Image {idx + 1}/{len(self.images)}")
        print(f"Path: {image_path}")
        print("="*70)
        
        # Display by category
        print("\n🎭 CHARACTERS:")
        if tags.get('characters'):
            for i, (tag, conf) in enumerate(tags['characters'][:5]):
                print(f"  {i+1}. {tag} ({conf:.2%})")
        else:
            print("  None detected")
        
        print("\n🎨 STYLES:")
        if tags.get('styles'):
            for i, (tag, conf) in enumerate(tags['styles'][:5]):
                print(f"  {i+1}. {tag} ({conf:.2%})")
        else:
            print("  None detected")
        
        print("\n⚠️  NSFW:")
        if tags.get('nsfw'):
            for i, (tag, conf) in enumerate(tags['nsfw'][:3]):
                print(f"  {i+1}. {tag} ({conf:.2%})")
        else:
            print("  SFW (no NSFW content detected)")
        
        print("\n📋 ALL TAGS (top 20):")
        all_tags = tags.get('general', [])[:20]
        for i, (tag, conf) in enumerate(all_tags, 1):
            print(f"  {tag} ({conf:.2%})", end="  ")
            if i % 3 == 0:
                print()
        print("\n")
        
        return True
    
    def show_menu(self):
        """Show interaction menu"""
        print("="*70)
        print("OPTIONS:")
        print("  n     - Next image")
        print("  p     - Previous image")
        print("  c N   - Set character (e.g., 'c Asuna')")
        print("  s N   - Set style (e.g., 's Anime')")
        print("  x     - Mark as NSFW")
        print("  safe  - Mark as SFW")
        print("  skip  - Skip this image")
        print("  show  - Show edits for this image")
        print("  save  - Save all edits and exit")
        print("  quit  - Exit without saving")
        print("="*70)
    
    def apply_edit(self, command: str):
        """Apply user edit"""
        image_path = self.images[self.current_idx]
        
        if image_path not in self.edits:
            self.edits[image_path] = {}
        
        parts = command.split(' ', 1)
        cmd = parts[0].lower()
        arg = parts[1] if len(parts) > 1 else None
        
        if cmd == 'c' and arg:
            self.edits[image_path]['character'] = arg
            print(f"✅ Character set to: {arg}")
        
        elif cmd == 's' and arg:
            self.edits[image_path]['style'] = arg
            print(f"✅ Style set to: {arg}")
        
        elif cmd == 'x':
            self.edits[image_path]['nsfw'] = True
            print("✅ Marked as NSFW")
        
        elif cmd == 'safe':
            self.edits[image_path]['nsfw'] = False
            print("✅ Marked as SFW")
        
        else:
            print("❌ Invalid command")
    
    def run_interactive(self):
        """Run interactive review loop"""
        print("\n🏷️  TAG REVIEW TOOL")
        print(f"Reviewing {len(self.images)} images\n")
        
        while self.current_idx < len(self.images):
            if not self.display_image_tags(self.current_idx):
                break
            
            self.show_menu()
            
            try:
                user_input = input("\nCommand: ").strip()
                
                if not user_input:
                    continue
                
                if user_input == 'n':
                    self.current_idx += 1
                    self.stats['reviewed'] += 1
                
                elif user_input == 'p':
                    self.current_idx = max(0, self.current_idx - 1)
                
                elif user_input.startswith('c ') or user_input.startswith('s '):
                    self.apply_edit(user_input)
                    self.stats['edited'] += 1
                
                elif user_input in ['x', 'safe']:
                    self.apply_edit(user_input)
                    self.stats['edited'] += 1
                
                elif user_input == 'skip':
                    self.current_idx += 1
                    self.stats['skipped'] += 1
                
                elif user_input == 'show':
                    image_path = self.images[self.current_idx]
                    if image_path in self.edits:
                        print(f"\n📝 Current edits:\n{json.dumps(self.edits[image_path], indent=2)}")
                    else:
                        print("No edits for this image yet")
                
                elif user_input == 'save':
                    self.save_edits()
                    break
                
                elif user_input == 'quit':
                    print("Exiting without saving...")
                    break
                
                else:
                    print("❌ Unknown command")
            
            except KeyboardInterrupt:
                print("\n\nExiting...")
                break
    
    def save_edits(self):
        """Save edits to JSON file"""
        output_file = self.tags_json.parent / f"{self.tags_json.stem}_reviewed.json"
        
        # Apply edits to original data
        for image_path, edits in self.edits.items():
            if 'character' in edits:
                self.tags_data[image_path]['_manual_character'] = edits['character']
            if 'style' in edits:
                self.tags_data[image_path]['_manual_style'] = edits['style']
            if 'nsfw' in edits:
                self.tags_data[image_path]['_manual_nsfw'] = edits['nsfw']
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(self.tags_data, f, indent=2, ensure_ascii=False)
        
        print(f"\n✅ Edits saved to: {output_file}")
        print(f"\n📊 Review Statistics:")
        print(f"  Images reviewed: {self.stats['reviewed']}")
        print(f"  Images edited: {self.stats['edited']}")
        print(f"  Images skipped: {self.stats['skipped']}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python tag_review_tool.py <tags.json>")
        print("\nExample:")
        print("  python tag_review_tool.py tags_output.json")
        sys.exit(1)
    
    tags_json = sys.argv[1]
    
    try:
        reviewer = TagReviewTool(tags_json)
        reviewer.run_interactive()
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
