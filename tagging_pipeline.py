#!/usr/bin/env python3
"""
Complete Image Tagging Pipeline
Orchestrates: Tag Detection → Folder Organization → Manual Review → Database Import
"""

import json
import subprocess
import sys
from pathlib import Path
from typing import Dict

class TaggingPipeline:
    """Orchestrate the complete tagging workflow"""
    
    def __init__(self):
        self.steps_completed = []
    
    def step_1_tag_images(self, image_folder: str, output_json: str):
        """Step 1: Run wd14-tagger on all images"""
        print("\n" + "="*70)
        print("STEP 1: AUTO-TAG IMAGES WITH wd14-TAGGER")
        print("="*70)
        
        try:
            subprocess.run([
                sys.executable, "wd14_tagger_runner.py",
                image_folder,
                output_json
            ], check=True)
            self.steps_completed.append("Tag Detection")
            return True
        except subprocess.CalledProcessError:
            print("❌ Tagging failed!")
            return False
    
    def step_2_organize_folders(self, tags_json: str, output_dir: str, use_symlink: bool = False):
        """Step 2: Organize images into folders"""
        print("\n" + "="*70)
        print("STEP 2: ORGANIZE IMAGES INTO FOLDERS")
        print("="*70)
        
        try:
            cmd = [
                sys.executable, "folder_organizer.py",
                tags_json,
                output_dir
            ]
            if use_symlink:
                cmd.append("--symlink")
            
            subprocess.run(cmd, check=True)
            self.steps_completed.append("Folder Organization")
            return True
        except subprocess.CalledProcessError:
            print("❌ Folder organization failed!")
            return False
    
    def step_3_manual_review(self, tags_json: str):
        """Step 3: Manual tag review and editing"""
        print("\n" + "="*70)
        print("STEP 3: MANUAL TAG REVIEW")
        print("="*70)
        print("This is optional but HIGHLY RECOMMENDED!")
        print("Correct character names and verify detections.\n")
        
        response = input("Run manual review? (y/n): ").strip().lower()
        
        if response == 'y':
            try:
                subprocess.run([
                    sys.executable, "tag_review_tool.py",
                    tags_json
                ], check=True)
                self.steps_completed.append("Manual Review")
                return True
            except subprocess.CalledProcessError:
                print("⚠️  Manual review cancelled")
                return False
        else:
            print("⏭️  Skipping manual review")
            return False
    
    def print_summary(self):
        """Print pipeline summary"""
        print("\n" + "="*70)
        print("✅ TAGGING PIPELINE COMPLETE")
        print("="*70)
        print("\nSteps completed:")
        for step in self.steps_completed:
            print(f"  ✓ {step}")
        
        print("\n📁 Next: Your images are organized by character/style/nsfw_status")
        print("         and ready for database import!")
        print("\n💡 Tips:")
        print("  • Review the organized folder structure on D: drive")
        print("  • Manually move/organize any misfiled images")
        print("  • Use bulk_import_example.py to import into database")
        print("="*70 + "\n")


def main():
    """Run complete pipeline"""
    print("\n" + "🎨 "*10)
    print("IMAGE TAGGING PIPELINE - COMPLETE WORKFLOW")
    print("🎨 "*10)
    
    # Configuration
    print("\nConfiguration:")
    image_folder = input("📁 Image folder path (e.g., D:/My_Images): ").strip()
    output_dir = input("📁 Organized output directory (e.g., D:/organized_images): ").strip()
    
    # Check folders exist
    if not Path(image_folder).exists():
        print(f"❌ Image folder not found: {image_folder}")
        return
    
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    # Tagging options
    print("\nTagging Options:")
    use_symlink = input("Use symlinks instead of copying? (y/n, saves space): ").strip().lower() == 'y'
    
    tags_json = str(Path(output_dir) / "tags_output.json")
    
    # Run pipeline
    pipeline = TaggingPipeline()
    
    # Step 1: Tag images
    if not pipeline.step_1_tag_images(image_folder, tags_json):
        return
    
    # Step 2: Organize folders
    if not pipeline.step_2_organize_folders(tags_json, output_dir, use_symlink):
        return
    
    # Step 3: Manual review (optional)
    pipeline.step_3_manual_review(tags_json)
    
    # Summary
    pipeline.print_summary()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Pipeline cancelled by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
