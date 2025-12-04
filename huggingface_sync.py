#!/usr/bin/env python3
"""
HuggingFace Model Hub Metadata Sync
Sync LoRA and model information from HuggingFace Hub
"""

import requests
import json
from pathlib import Path
from typing import Dict, Optional
from tqdm import tqdm
import time

class HuggingFaceSyncer:
    """Sync metadata from HuggingFace Hub"""
    
    def __init__(self, api_key: Optional[str] = None, cache_dir: str = "./hf_cache"):
        """Initialize HuggingFace syncer"""
        self.api_key = api_key
        self.base_url = "https://huggingface.co/api"
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
        
        self.headers = {}
        if api_key:
            self.headers['Authorization'] = f'Bearer {api_key}'
        
        print(f"🤗 HuggingFace Syncer initialized")
    
    def search_model(self, query: str, model_type: str = "diffusers") -> list:
        """
        Search for models on HuggingFace
        
        Args:
            query: Search query
            model_type: Model type filter
        
        Returns:
            List of search results
        """
        cache_file = self.cache_dir / f"search_hf_{query}.json"
        
        if cache_file.exists():
            with open(cache_file, 'r') as f:
                return json.load(f)
        
        try:
            params = {
                'search': query,
                'filter': model_type,
                'limit': 10
            }
            
            response = requests.get(
                f"{self.base_url}/models",
                params=params,
                headers=self.headers,
                timeout=10
            )
            response.raise_for_status()
            
            results = response.json()
            
            # Cache
            with open(cache_file, 'w') as f:
                json.dump(results, f, indent=2)
            
            return results
        
        except Exception as e:
            print(f"   ⚠️  Error searching HF: {e}")
            return []
    
    def get_repo_info(self, repo_id: str) -> Optional[Dict]:
        """
        Get detailed info about a repository
        
        Args:
            repo_id: Repository ID (e.g., 'username/model-name')
        
        Returns:
            Repository info
        """
        cache_file = self.cache_dir / f"repo_{repo_id.replace('/', '_')}.json"
        
        if cache_file.exists():
            with open(cache_file, 'r') as f:
                return json.load(f)
        
        try:
            response = requests.get(
                f"{self.base_url}/repos/info",
                params={'repo_id': repo_id, 'repo_type': 'model'},
                headers=self.headers,
                timeout=10
            )
            response.raise_for_status()
            
            data = response.json()
            
            with open(cache_file, 'w') as f:
                json.dump(data, f, indent=2)
            
            return data
        
        except Exception as e:
            print(f"   ⚠️  Error fetching {repo_id}: {e}")
            return None
    
    def enrich_model_metadata(self, repo_info: Dict) -> Dict:
        """Extract useful metadata from HF repo info"""
        enriched = {
            'hf_repo_id': repo_info.get('repo_id'),
            'name': repo_info.get('repo_id', '').split('/')[-1],
            'author': repo_info.get('repo_id', '').split('/')[0],
            'description': repo_info.get('description'),
            'likes': repo_info.get('likes', 0),
            'downloads': repo_info.get('downloads', 0),
            'hf_url': f"https://huggingface.co/{repo_info.get('repo_id')}",
            'tags': repo_info.get('tags', []),
            'library_name': repo_info.get('library_name'),
            'last_modified': repo_info.get('last_modified'),
            'private': repo_info.get('private', False),
        }
        
        return enriched
    
    def sync_models(self, model_names: list) -> Dict:
        """Sync multiple models from HuggingFace"""
        enriched_db = {'models': {}}
        
        print(f"\n🤗 Syncing {len(model_names)} models from HuggingFace...")
        for model_name in tqdm(model_names, desc="HF Models"):
            # Try common prefixes
            for prefix in ['', 'diffusers/', 'loras/']:
                repo_id = f"{prefix}{model_name}".strip('/')
                info = self.get_repo_info(repo_id)
                if info:
                    enriched_db['models'][model_name] = self.enrich_model_metadata(info)
                    break
            
            time.sleep(0.3)  # Rate limiting
        
        return enriched_db


class TensorArtSyncer:
    """Sync metadata from TensorArt API"""
    
    def __init__(self, api_key: str, cache_dir: str = "./tensorart_cache"):
        """Initialize TensorArt syncer"""
        self.api_key = api_key
        self.base_url = "https://api.tensorart.io"
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
        
        self.headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        }
        
        print(f"🎨 TensorArt Syncer initialized")
    
    def search_model(self, query: str) -> list:
        """Search for models on TensorArt"""
        cache_file = self.cache_dir / f"search_{query}.json"
        
        if cache_file.exists():
            with open(cache_file, 'r') as f:
                return json.load(f)
        
        try:
            # TensorArt API endpoint for model search
            response = requests.get(
                f"{self.base_url}/v1/models/search",
                params={'q': query},
                headers=self.headers,
                timeout=10
            )
            response.raise_for_status()
            
            results = response.json().get('data', [])
            
            with open(cache_file, 'w') as f:
                json.dump(results, f, indent=2)
            
            return results
        
        except Exception as e:
            print(f"   ⚠️  Error searching TensorArt: {e}")
            return []
    
    def get_model_info(self, model_id: str) -> Optional[Dict]:
        """Get detailed model info from TensorArt"""
        cache_file = self.cache_dir / f"model_{model_id}.json"
        
        if cache_file.exists():
            with open(cache_file, 'r') as f:
                return json.load(f)
        
        try:
            response = requests.get(
                f"{self.base_url}/v1/models/{model_id}",
                headers=self.headers,
                timeout=10
            )
            response.raise_for_status()
            
            data = response.json().get('data', {})
            
            with open(cache_file, 'w') as f:
                json.dump(data, f, indent=2)
            
            return data
        
        except Exception as e:
            print(f"   ⚠️  Error fetching TensorArt model: {e}")
            return None
    
    def enrich_model_metadata(self, model_info: Dict) -> Dict:
        """Extract useful metadata from TensorArt"""
        enriched = {
            'tensorart_id': model_info.get('id'),
            'name': model_info.get('name'),
            'description': model_info.get('description'),
            'creator': model_info.get('creator_name'),
            'rating': model_info.get('rating'),
            'uses': model_info.get('use_count', 0),
            'tensorart_url': f"https://www.tensorart.io/models/{model_info.get('id')}",
            'tags': model_info.get('tags', []),
        }
        
        return enriched
    
    def sync_models(self, model_names: list) -> Dict:
        """Sync models from TensorArt"""
        enriched_db = {'models': {}}
        
        print(f"\n🎨 Syncing {len(model_names)} models from TensorArt...")
        for model_name in tqdm(model_names, desc="TensorArt Models"):
            results = self.search_model(model_name)
            if results:
                model_info = self.get_model_info(results[0]['id'])
                if model_info:
                    enriched_db['models'][model_name] = self.enrich_model_metadata(model_info)
            
            time.sleep(0.5)  # Rate limiting
        
        return enriched_db


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 3:
        print("Usage: python huggingface_sync.py <hf_token> <model_names_file> [output.json]")
        print("   or: python huggingface_sync.py tensorart <tensorart_token> <model_names> [output.json]")
        sys.exit(1)
    
    if sys.argv[1].lower() == 'tensorart':
        token = sys.argv[2]
        models_file = sys.argv[3]
        output = sys.argv[4] if len(sys.argv) > 4 else "tensorart_enriched.json"
        
        with open(models_file, 'r') as f:
            models = json.load(f)
        
        syncer = TensorArtSyncer(token)
        enriched = syncer.sync_models(models)
        
        with open(output, 'w') as f:
            json.dump(enriched, f, indent=2)
        
        print(f"✅ Saved to {output}")
    
    else:
        hf_token = sys.argv[1]
        models_file = sys.argv[2]
        output = sys.argv[3] if len(sys.argv) > 3 else "hf_enriched.json"
        
        with open(models_file, 'r') as f:
            models = json.load(f)
        
        syncer = HuggingFaceSyncer(api_key=hf_token)
        enriched = syncer.sync_models(models)
        
        with open(output, 'w') as f:
            json.dump(enriched, f, indent=2)
        
        print(f"✅ Saved to {output}")

