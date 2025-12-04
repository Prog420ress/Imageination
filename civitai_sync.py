#!/usr/bin/env python3
"""
CivitAI Metadata Sync
Sync LoRA and checkpoint information from CivitAI API
"""

import requests
import json
from pathlib import Path
from typing import Dict, List, Optional
from tqdm import tqdm
import time

class CivitAISyncer:
    """Sync metadata from CivitAI"""
    
    def __init__(self, api_key: Optional[str] = None, cache_dir: str = "./civitai_cache"):
        """
        Initialize CivitAI syncer
        
        Args:
            api_key: CivitAI API key (optional, for faster requests)
            cache_dir: Directory to cache API responses
        """
        self.api_key = api_key
        self.base_url = "https://api.civitai.com/v1"
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
        
        self.headers = {}
        if api_key:
            self.headers['Authorization'] = f'Bearer {api_key}'
        
        print(f"🎨 CivitAI Syncer initialized")
        if api_key:
            print(f"   Using API key authentication")
        else:
            print(f"   ⚠️  No API key provided (rate limited)")
    
    def search_model(self, query: str, model_type: str = "LORA") -> List[Dict]:
        """
        Search for a model on CivitAI
        
        Args:
            query: Search query (model name)
            model_type: 'LORA', 'Checkpoint', 'VAE', 'TextualInversion'
        
        Returns:
            List of model results
        """
        cache_file = self.cache_dir / f"search_{query}_{model_type}.json"
        
        # Check cache first
        if cache_file.exists():
            with open(cache_file, 'r') as f:
                return json.load(f)
        
        try:
            params = {
                'query': query,
                'type': model_type,
                'limit': 10
            }
            
            response = requests.get(
                f"{self.base_url}/models",
                params=params,
                headers=self.headers,
                timeout=10
            )
            response.raise_for_status()
            
            data = response.json()
            results = data.get('items', [])
            
            # Cache results
            with open(cache_file, 'w') as f:
                json.dump(results, f, indent=2)
            
            return results
        
        except requests.exceptions.RequestException as e:
            print(f"   ⚠️  Error searching '{query}': {e}")
            return []
    
    def get_model_details(self, model_id: int) -> Optional[Dict]:
        """
        Get detailed information about a model
        
        Args:
            model_id: CivitAI model ID
        
        Returns:
            Model details dict
        """
        cache_file = self.cache_dir / f"model_{model_id}.json"
        
        # Check cache
        if cache_file.exists():
            with open(cache_file, 'r') as f:
                return json.load(f)
        
        try:
            response = requests.get(
                f"{self.base_url}/models/{model_id}",
                headers=self.headers,
                timeout=10
            )
            response.raise_for_status()
            
            data = response.json()
            
            # Cache results
            with open(cache_file, 'w') as f:
                json.dump(data, f, indent=2)
            
            return data
        
        except requests.exceptions.RequestException as e:
            print(f"   ⚠️  Error fetching model {model_id}: {e}")
            return None
    
    def enrich_model_metadata(self, model_info: Dict) -> Dict:
        """
        Extract useful metadata from CivitAI model info
        
        Args:
            model_info: Raw model info from CivitAI API
        
        Returns:
            Enriched metadata dict
        """
        enriched = {
            'civitai_id': model_info.get('id'),
            'name': model_info.get('name'),
            'type': model_info.get('type'),
            'description': model_info.get('description'),
            'creator': model_info.get('creator', {}).get('username'),
            'creator_url': f"https://civitai.com/user/{model_info.get('creator', {}).get('username')}",
            'rating': model_info.get('stats', {}).get('rating'),
            'rating_count': model_info.get('stats', {}).get('ratingCount'),
            'download_count': model_info.get('stats', {}).get('downloadCount'),
            'favorite_count': model_info.get('stats', {}).get('favoriteCount'),
            'civitai_url': f"https://civitai.com/models/{model_info.get('id')}",
            'tags': model_info.get('tags', []),
            'nsfw': model_info.get('nsfw', False),
            'versions': []
        }
        
        # Extract version info
        for version in model_info.get('modelVersions', []):
            enriched['versions'].append({
                'name': version.get('name'),
                'description': version.get('description'),
                'base_model': version.get('baseModel'),
                'training_status': version.get('trainingStatus'),
                'files': [
                    {
                        'name': f.get('name'),
                        'size_kb': f.get('sizeKB'),
                        'download_url': f.get('downloadUrl')
                    }
                    for f in version.get('files', [])
                ]
            })
        
        return enriched
    
    def sync_lora(self, lora_name: str) -> Optional[Dict]:
        """
        Sync LoRA metadata from CivitAI
        
        Args:
            lora_name: LoRA name (e.g., 'dreambooth_asuna_v2')
        
        Returns:
            Enriched metadata or None
        """
        # Search for model
        results = self.search_model(lora_name, "LORA")
        
        if not results:
            print(f"   ❌ LoRA not found on CivitAI: {lora_name}")
            return None
        
        # Get details of first result
        best_match = results[0]
        details = self.get_model_details(best_match['id'])
        
        if not details:
            return None
        
        enriched = self.enrich_model_metadata(details)
        print(f"   ✅ Synced LoRA: {enriched['name']}")
        
        return enriched
    
    def sync_checkpoint(self, checkpoint_name: str) -> Optional[Dict]:
        """
        Sync checkpoint metadata from CivitAI
        
        Args:
            checkpoint_name: Checkpoint name (e.g., 'sd_xl_turbo')
        
        Returns:
            Enriched metadata or None
        """
        results = self.search_model(checkpoint_name, "Checkpoint")
        
        if not results:
            print(f"   ❌ Checkpoint not found on CivitAI: {checkpoint_name}")
            return None
        
        best_match = results[0]
        details = self.get_model_details(best_match['id'])
        
        if not details:
            return None
        
        enriched = self.enrich_model_metadata(details)
        print(f"   ✅ Synced Checkpoint: {enriched['name']}")
        
        return enriched
    
    def sync_all_models(self, metadata_file: str, output_file: str = None) -> Dict:
        """
        Sync all models found in metadata JSON
        
        Args:
            metadata_file: Path to metadata JSON from extract_image_metadata.py
            output_file: Optional output file for enriched metadata
        
        Returns:
            Dict with all enriched metadata
        """
        with open(metadata_file, 'r') as f:
            metadata = json.load(f)
        
        enriched_db = {
            'loras': {},
            'checkpoints': {},
            'embeddings': {},
            'vae': {},
            'last_synced': str(Path.cwd())
        }
        
        # Collect unique models
        all_loras = set()
        all_checkpoints = set()
        all_embeddings = set()
        all_vaes = set()
        
        for image_data in metadata.values():
            gen_meta = image_data.get('generation_metadata', {})
            all_loras.update(gen_meta.get('loras', []))
            all_checkpoints.update(gen_meta.get('checkpoints', []))
            all_embeddings.update(gen_meta.get('embeddings', []))
            all_vaes.update(gen_meta.get('vae', []))
        
        # Sync LoRAs
        print(f"\n🎨 Syncing {len(all_loras)} LoRAs from CivitAI...")
        for lora in tqdm(all_loras, desc="LoRAs"):
            # Extract name without path/extension
            lora_name = Path(lora).stem
            synced = self.sync_lora(lora_name)
            if synced:
                enriched_db['loras'][lora_name] = synced
            time.sleep(0.5)  # Rate limiting
        
        # Sync Checkpoints
        print(f"\n🔧 Syncing {len(all_checkpoints)} Checkpoints from CivitAI...")
        for checkpoint in tqdm(all_checkpoints, desc="Checkpoints"):
            ckpt_name = Path(checkpoint).stem
            synced = self.sync_checkpoint(ckpt_name)
            if synced:
                enriched_db['checkpoints'][ckpt_name] = synced
            time.sleep(0.5)  # Rate limiting
        
        # Sync Embeddings
        print(f"\n📝 Syncing {len(all_embeddings)} Embeddings from CivitAI...")
        for embedding in tqdm(all_embeddings, desc="Embeddings"):
            emb_name = Path(embedding).stem
            results = self.search_model(emb_name, "TextualInversion")
            if results:
                details = self.get_model_details(results[0]['id'])
                if details:
                    enriched_db['embeddings'][emb_name] = self.enrich_model_metadata(details)
            time.sleep(0.5)
        
        # Sync VAEs
        print(f"\n🎭 Syncing {len(all_vaes)} VAE models from CivitAI...")
        for vae in tqdm(all_vaes, desc="VAEs"):
            vae_name = Path(vae).stem
            results = self.search_model(vae_name, "VAE")
            if results:
                details = self.get_model_details(results[0]['id'])
                if details:
                    enriched_db['vae'][vae_name] = self.enrich_model_metadata(details)
            time.sleep(0.5)
        
        # Save results
        if output_file:
            with open(output_file, 'w') as f:
                json.dump(enriched_db, f, indent=2, ensure_ascii=False)
            print(f"\n✅ Enriched metadata saved to: {output_file}")
        
        return enriched_db
    
    def print_summary(self, enriched_db: Dict):
        """Print summary of synced metadata"""
        print("\n" + "="*70)
        print("✅ CIVITAI SYNC SUMMARY")
        print("="*70)
        print(f"LoRAs synced: {len(enriched_db['loras'])}")
        print(f"Checkpoints synced: {len(enriched_db['checkpoints'])}")
        print(f"Embeddings synced: {len(enriched_db['embeddings'])}")
        print(f"VAEs synced: {len(enriched_db['vae'])}")
        
        print(f"\n📊 Top LoRAs by rating:")
        sorted_loras = sorted(
            enriched_db['loras'].items(),
            key=lambda x: x[1].get('rating', 0),
            reverse=True
        )[:5]
        for name, data in sorted_loras:
            rating = data.get('rating', 'N/A')
            downloads = data.get('download_count', 0)
            print(f"   {name}: ⭐ {rating} ({downloads:,} downloads)")
        
        print("="*70 + "\n")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python civitai_sync.py <api_key> <metadata.json> [output.json]")
        print("\nExample:")
        print("  python civitai_sync.py 'your_api_key' image_metadata.json civitai_enriched.json")
        print("\nNote: Get API key from https://civitai.com/user/account")
        sys.exit(1)
    
    api_key = sys.argv[1] if sys.argv[1] != "none" else None
    metadata_file = sys.argv[2]
    output_file = sys.argv[3] if len(sys.argv) > 3 else "civitai_enriched.json"
    
    try:
        syncer = CivitAISyncer(api_key=api_key)
        enriched = syncer.sync_all_models(metadata_file, output_file)
        syncer.print_summary(enriched)
    
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
