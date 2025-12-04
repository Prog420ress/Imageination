#!/usr/bin/env python3
"""
Unified API Sync Orchestrator
Manages syncing from multiple sources: CivitAI, HuggingFace, TensorArt
"""

import json
from pathlib import Path
from typing import Dict, Optional
from tqdm import tqdm
import importlib

class UnifiedAPISyncer:
    """Orchestrate syncing from multiple APIs"""
    
    def __init__(self, config_file: str = "api_config.json"):
        """
        Initialize with configuration
        
        Args:
            config_file: Path to API configuration file
        """
        self.config_file = Path(config_file)
        
        if not self.config_file.exists():
            print(f"❌ Config file not found: {config_file}")
            print("   Create one using: cp api_config.json.template api_config.json")
            raise FileNotFoundError(config_file)
        
        with open(self.config_file, 'r') as f:
            self.config = json.load(f)
        
        print("🔌 Unified API Syncer initialized")
        self._validate_config()
    
    def _validate_config(self):
        """Validate API configuration"""
        print("\n📋 Checking API Configuration:\n")
        
        for api_name, api_config in self.config['apis'].items():
            if not api_config.get('enabled'):
                print(f"   ⊘ {api_name}: DISABLED")
                continue
            
            api_key = api_config.get('api_key', 'NOT_SET')
            if api_key == 'NOT_SET' or api_key.startswith('YOUR_'):
                print(f"   ⚠️  {api_name}: API key not configured")
                print(f"       Get key from: {api_config.get('get_key_from')}")
            else:
                key_preview = api_key[:10] + "..." if len(api_key) > 10 else api_key
                print(f"   ✅ {api_name}: Configured ({key_preview})")
    
    def sync_all_apis(self, metadata_file: str, output_dir: str = "./synced_metadata") -> Dict:
        """
        Sync from all enabled APIs
        
        Args:
            metadata_file: Metadata JSON with models
            output_dir: Directory for output files
        
        Returns:
            Combined metadata from all sources
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        combined_metadata = {
            'civitai': {},
            'huggingface': {},
            'tensorart': {},
            'merged': {},
            'sources_used': [],
            'config': self.config['metadata_enrichment']
        }
        
        # Load model metadata
        with open(metadata_file, 'r') as f:
            models = json.load(f)
        
        # Sync CivitAI
        if self.config['apis']['civitai'].get('enabled'):
            try:
                from civitai_sync import CivitAISyncer
                
                api_key = self.config['apis']['civitai'].get('api_key')
                if not api_key.startswith('YOUR_'):
                    syncer = CivitAISyncer(api_key=api_key)
                    result = syncer.sync_all_models(metadata_file, 
                                                    str(output_path / "civitai_metadata.json"))
                    combined_metadata['civitai'] = result
                    combined_metadata['sources_used'].append('civitai')
            except Exception as e:
                print(f"   ❌ CivitAI sync failed: {e}")
        
        # Sync HuggingFace
        if self.config['apis']['huggingface'].get('enabled'):
            try:
                from huggingface_sync import HuggingFaceSyncer
                
                api_key = self.config['apis']['huggingface'].get('api_key')
                if not api_key.startswith('YOUR_'):
                    syncer = HuggingFaceSyncer(api_key=api_key)
                    # Would need to extract model names
                    # result = syncer.sync_models(model_names)
                    # combined_metadata['huggingface'] = result
            except Exception as e:
                print(f"   ❌ HuggingFace sync failed: {e}")
        
        # Merge metadata intelligently
        combined_metadata['merged'] = self._merge_metadata_sources(
            combined_metadata['civitai'],
            combined_metadata['huggingface'],
            combined_metadata['tensorart']
        )
        
        # Save combined results
        output_file = output_path / "combined_metadata.json"
        with open(output_file, 'w') as f:
            json.dump(combined_metadata, f, indent=2, ensure_ascii=False)
        
        print(f"\n✅ Combined metadata saved to: {output_file}")
        
        return combined_metadata
    
    def _merge_metadata_sources(self, civitai_data: Dict, hf_data: Dict, ta_data: Dict) -> Dict:
        """
        Intelligently merge metadata from multiple sources
        Priority: CivitAI > HuggingFace > TensorArt
        """
        merged = {}
        
        # Collect all models from all sources
        all_models = set()
        
        for model_data in [civitai_data, hf_data, ta_data]:
            if isinstance(model_data, dict):
                all_models.update(model_data.get('loras', {}).keys())
                all_models.update(model_data.get('checkpoints', {}).keys())
                all_models.update(model_data.get('models', {}).keys())
        
        # Merge, preferring CivitAI data
        for model in all_models:
            merged[model] = {
                'civitai': civitai_data.get('loras', {}).get(model) or
                           civitai_data.get('checkpoints', {}).get(model),
                'huggingface': hf_data.get('models', {}).get(model),
                'tensorart': ta_data.get('models', {}).get(model),
                'primary_source': None
            }
            
            # Determine primary source (prefer CivitAI)
            if merged[model]['civitai']:
                merged[model]['primary_source'] = 'civitai'
            elif merged[model]['huggingface']:
                merged[model]['primary_source'] = 'huggingface'
            elif merged[model]['tensorart']:
                merged[model]['primary_source'] = 'tensorart'
        
        return merged
    
    def import_to_database(self, combined_metadata_file: str, db_connection: str):
        """
        Import merged metadata into database
        
        Args:
            combined_metadata_file: Path to combined metadata JSON
            db_connection: Database connection string
        """
        print("\n💾 Importing metadata to database...")
        print("   (Implementation depends on database schema)")
        print(f"   Load from: {combined_metadata_file}")
    
    def print_summary(self, combined_metadata: Dict):
        """Print summary of synced data"""
        print("\n" + "="*70)
        print("📊 UNIFIED API SYNC SUMMARY")
        print("="*70)
        
        print(f"\nSources synced: {', '.join(combined_metadata['sources_used'])}")
        
        if combined_metadata['civitai']:
            cv = combined_metadata['civitai']
            print(f"\n🎨 CivitAI:")
            print(f"   LoRAs: {len(cv.get('loras', {}))}")
            print(f"   Checkpoints: {len(cv.get('checkpoints', {}))}")
        
        if combined_metadata['huggingface']:
            hf = combined_metadata['huggingface']
            print(f"\n🤗 HuggingFace:")
            print(f"   Models: {len(hf.get('models', {}))}")
        
        if combined_metadata['tensorart']:
            ta = combined_metadata['tensorart']
            print(f"\n🎨 TensorArt:")
            print(f"   Models: {len(ta.get('models', {}))}")
        
        print(f"\n✅ Total unique models: {len(combined_metadata['merged'])}")
        print("="*70 + "\n")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python unified_api_sync.py <metadata_file> [config.json] [output_dir]")
        print("\nExample:")
        print("  python unified_api_sync.py image_metadata.json api_config.json ./synced")
        sys.exit(1)
    
    metadata_file = sys.argv[1]
    config_file = sys.argv[2] if len(sys.argv) > 2 else "api_config.json"
    output_dir = sys.argv[3] if len(sys.argv) > 3 else "./synced_metadata"
    
    try:
        syncer = UnifiedAPISyncer(config_file)
        result = syncer.sync_all_apis(metadata_file, output_dir)
        syncer.print_summary(result)
    
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

