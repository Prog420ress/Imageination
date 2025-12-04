#!/usr/bin/env python3
"""
Extract Image Metadata - LoRAs, Checkpoints, Embeddings
Extracts metadata from PNG/JPEG files created by ComfyUI and SD-WebUI-Forge
Includes: LoRA models, Checkpoints, VAE, Embeddings, Prompts, Settings
"""

import json
import os
from pathlib import Path
from PIL import Image
from PIL.PngImagePlugin import PngInfo
from typing import Dict, List, Tuple
import re

class ImageMetadataExtractor:
    """Extract generation metadata from images"""
    
    def __init__(self):
        """Initialize extractor"""
        self.metadata_formats = {
            'comfyui': self._parse_comfyui_metadata,
            'webui': self._parse_webui_metadata,
            'automatic1111': self._parse_a1111_metadata,
            'forge': self._parse_forge_metadata,
        }
    
    def extract_metadata(self, image_path: str) -> Dict:
        """
        Extract all metadata from image
        
        Args:
            image_path: Path to image file
        
        Returns:
            Dict with all extracted metadata
        """
        image_path = Path(image_path)
        
        if not image_path.exists():
            return {'error': f'File not found: {image_path}'}
        
        metadata = {
            'filename': image_path.name,
            'path': str(image_path),
            'format': image_path.suffix.lower(),
        }
        
        try:
            img = Image.open(image_path)
            
            # Extract PNG metadata
            if image_path.suffix.lower() == '.png':
                metadata.update(self._extract_png_metadata(img))
            
            # Try different formats
            for format_name, parser in self.metadata_formats.items():
                parsed = parser(metadata.get('raw_metadata', {}))
                if parsed:
                    metadata[f'{format_name}_metadata'] = parsed
            
            return metadata
        
        except Exception as e:
            metadata['error'] = str(e)
            return metadata
    
    def _extract_png_metadata(self, img: Image) -> Dict:
        """Extract PNG metadata chunks"""
        metadata = {}
        
        if hasattr(img, 'info'):
            raw_metadata = {}
            for key, value in img.info.items():
                raw_metadata[key] = value
            
            metadata['raw_metadata'] = raw_metadata
            
            # Common metadata keys
            if 'parameters' in raw_metadata:
                metadata['parameters'] = raw_metadata['parameters']
            if 'prompt' in raw_metadata:
                metadata['prompt'] = raw_metadata['prompt']
            if 'negative_prompt' in raw_metadata:
                metadata['negative_prompt'] = raw_metadata['negative_prompt']
            if 'workflow' in raw_metadata:
                metadata['workflow'] = raw_metadata['workflow']
            if 'Comment' in raw_metadata:
                metadata['comment'] = raw_metadata['Comment']
        
        return metadata
    
    def _parse_comfyui_metadata(self, metadata: Dict) -> Dict:
        """Parse ComfyUI metadata format"""
        result = {
            'loras': [],
            'checkpoints': [],
            'vae': [],
            'embeddings': [],
            'samplers': [],
            'models': []
        }
        
        # ComfyUI stores workflow in JSON
        if 'workflow' in metadata:
            try:
                if isinstance(metadata['workflow'], str):
                    workflow = json.loads(metadata['workflow'])
                else:
                    workflow = metadata['workflow']
                
                result.update(self._extract_comfyui_models(workflow))
            except:
                pass
        
        return result if any(result.values()) else None
    
    def _extract_comfyui_models(self, workflow: Dict) -> Dict:
        """Extract models from ComfyUI workflow"""
        result = {
            'loras': [],
            'checkpoints': [],
            'vae': [],
            'embeddings': [],
            'samplers': [],
            'models': []
        }
        
        for node_id, node_data in workflow.items():
            if not isinstance(node_data, dict):
                continue
            
            inputs = node_data.get('inputs', {})
            class_type = node_data.get('class_type', '').lower()
            
            # LoRA nodes
            if 'lora' in class_type and 'lora_name' in inputs:
                result['loras'].append(inputs['lora_name'])
            
            # Checkpoint nodes
            if 'checkpoint' in class_type or 'ckpt' in class_type:
                if 'ckpt_name' in inputs:
                    result['checkpoints'].append(inputs['ckpt_name'])
                if 'model_name' in inputs:
                    result['checkpoints'].append(inputs['model_name'])
            
            # VAE nodes
            if 'vae' in class_type and 'vae_name' in inputs:
                result['vae'].append(inputs['vae_name'])
            
            # Embedding nodes
            if 'embedding' in class_type or 'clip' in class_type:
                if 'embedding_name' in inputs:
                    result['embeddings'].append(inputs['embedding_name'])
            
            # Sampler nodes
            if 'sampler' in class_type or 'ksampler' in class_type:
                if 'sampler_name' in inputs:
                    result['samplers'].append(inputs['sampler_name'])
            
            # Generic model loading
            if 'model' in inputs and isinstance(inputs['model'], str):
                if inputs['model'].endswith(('.safetensors', '.ckpt', '.pt')):
                    result['models'].append(inputs['model'])
        
        return result
    
    def _parse_webui_metadata(self, metadata: Dict) -> Dict:
        """Parse SD-WebUI (Automatic1111/Forge) metadata"""
        result = {
            'loras': [],
            'checkpoints': [],
            'vae': [],
            'embeddings': [],
            'samplers': [],
            'seed': None,
            'steps': None,
            'cfg': None
        }
        
        # WebUI stores parameters as text
        if 'parameters' in metadata:
            params_text = metadata['parameters']
            result.update(self._parse_webui_parameters(params_text))
        
        if 'prompt' in metadata:
            result.update(self._extract_from_prompt(metadata['prompt']))
        
        return result if any(v for v in result.values() if v) else None
    
    def _parse_webui_parameters(self, params_text: str) -> Dict:
        """Parse WebUI parameter text"""
        result = {}
        
        # Extract seed
        seed_match = re.search(r'Seed:\s*(\d+)', params_text)
        if seed_match:
            result['seed'] = seed_match.group(1)
        
        # Extract steps
        steps_match = re.search(r'Steps:\s*(\d+)', params_text)
        if steps_match:
            result['steps'] = int(steps_match.group(1))
        
        # Extract CFG
        cfg_match = re.search(r'Guidance:\s*([\d.]+)|CFG\s*scale:\s*([\d.]+)', params_text)
        if cfg_match:
            result['cfg'] = cfg_match.group(1) or cfg_match.group(2)
        
        # Extract sampler
        sampler_match = re.search(r'Sampler:\s*([^,\n]+)', params_text)
        if sampler_match:
            result['samplers'] = [sampler_match.group(1).strip()]
        
        # Extract model
        model_match = re.search(r'Model:\s*([^,\n]+)', params_text)
        if model_match:
            result['checkpoints'] = [model_match.group(1).strip()]
        
        return result
    
    def _extract_from_prompt(self, prompt: str) -> Dict:
        """Extract LoRAs and embeddings from prompt text"""
        result = {'loras': [], 'embeddings': []}
        
        # Find LoRA syntax: <lora:name:strength>
        lora_pattern = r'<lora:([^:>]+):[\d.]+>'
        result['loras'] = re.findall(lora_pattern, prompt)
        
        # Find embedding syntax: (embedding:name) or just (name)
        embedding_pattern = r'\(embedding:([^)]+)\)|\(([^:)]+)\)'
        embeddings = re.findall(embedding_pattern, prompt)
        result['embeddings'] = [e[0] or e[1] for e in embeddings]
        
        return result
    
    def _parse_a1111_metadata(self, metadata: Dict) -> Dict:
        """Parse Automatic1111 WebUI metadata (alias for WebUI)"""
        return self._parse_webui_metadata(metadata)
    
    def _parse_forge_metadata(self, metadata: Dict) -> Dict:
        """Parse SD-WebUI-Forge metadata"""
        # Forge is compatible with WebUI format
        return self._parse_webui_metadata(metadata)
    
    def extract_folder(self, folder_path: str, output_json: str = None) -> Dict[str, Dict]:
        """
        Extract metadata from all images in folder
        
        Args:
            folder_path: Path to folder
            output_json: Optional path to save results
        
        Returns:
            Dict with metadata for all images
        """
        folder = Path(folder_path)
        if not folder.exists():
            raise FileNotFoundError(f'Folder not found: {folder_path}')
        
        image_extensions = {'.png', '.jpg', '.jpeg', '.webp'}
        image_files = [f for f in folder.rglob('*') 
                      if f.suffix.lower() in image_extensions]
        
        results = {}
        
        print(f"\n📊 Extracting metadata from {len(image_files)} images...")
        
        for i, image_file in enumerate(image_files, 1):
            try:
                metadata = self.extract_metadata(str(image_file))
                results[str(image_file)] = metadata
                
                if i % 50 == 0:
                    print(f"   Processed {i}/{len(image_files)}")
            except Exception as e:
                print(f"   ⚠️  Error with {image_file.name}: {e}")
        
        # Save results
        if output_json:
            output_path = Path(output_json)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Convert to JSON-serializable format
            json_results = {}
            for img_path, metadata in results.items():
                json_results[img_path] = self._make_json_serializable(metadata)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(json_results, f, indent=2, ensure_ascii=False)
            
            print(f"\n✅ Metadata saved to: {output_json}")
        
        return results
    
    def _make_json_serializable(self, obj):
        """Convert objects to JSON-serializable format"""
        if isinstance(obj, dict):
            return {k: self._make_json_serializable(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [self._make_json_serializable(item) for item in obj]
        elif isinstance(obj, (str, int, float, bool, type(None))):
            return obj
        else:
            return str(obj)
    
    def print_summary(self, metadata: Dict):
        """Print extracted metadata nicely"""
        print("\n" + "="*70)
        print(f"Image: {metadata.get('filename', 'Unknown')}")
        print("="*70)
        
        for format_name in ['comfyui', 'webui', 'automatic1111', 'forge']:
            key = f'{format_name}_metadata'
            if key in metadata and metadata[key]:
                print(f"\n{format_name.upper()} Metadata:")
                meta = metadata[key]
                
                if meta.get('checkpoints'):
                    print(f"  Checkpoints: {', '.join(meta['checkpoints'])}")
                if meta.get('loras'):
                    print(f"  LoRAs: {', '.join(meta['loras'])}")
                if meta.get('vae'):
                    print(f"  VAE: {', '.join(meta['vae'])}")
                if meta.get('embeddings'):
                    print(f"  Embeddings: {', '.join(meta['embeddings'])}")
                if meta.get('samplers'):
                    print(f"  Samplers: {', '.join(meta['samplers'])}")
                if meta.get('seed'):
                    print(f"  Seed: {meta['seed']}")
                if meta.get('steps'):
                    print(f"  Steps: {meta['steps']}")
                if meta.get('cfg'):
                    print(f"  CFG Scale: {meta['cfg']}")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python extract_image_metadata.py <image_or_folder> [output.json]")
        print("\nExamples:")
        print("  Single image: python extract_image_metadata.py image.png")
        print("  Folder: python extract_image_metadata.py D:/images metadata.json")
        sys.exit(1)
    
    path = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    try:
        extractor = ImageMetadataExtractor()
        
        if Path(path).is_file():
            # Single image
            metadata = extractor.extract_metadata(path)
            extractor.print_summary(metadata)
        else:
            # Folder
            results = extractor.extract_folder(path, output_file)
            print(f"\n✅ Extracted metadata from {len(results)} images")
    
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
