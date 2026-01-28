#!/usr/bin/env python3
"""
Monitor progress of Eeyore model downloads.

Usage:
    python monitor_models.py              # Check all models
    python monitor_models.py --watch      # Continuously watch progress
"""

import argparse
import time
from pathlib import Path
import os

def get_model_info():
    """Get information about all models."""
    models_dir = Path('./data/models')
    
    models = {
        'sft': {
            'name': 'SFT Model',
            'expected_size': 16 * 1024**3,  # 16 GB in bytes
        },
        'eeyore_sft_epoch2_dpo_round1_epoch1_llama3.1_8B': {
            'name': 'DPO Round 1',
            'expected_size': 16 * 1024**3,
        },
        'eeyore_sft_epoch2_dpo_round2_epoch1_llama3.1_8B': {
            'name': 'DPO Round 2 (Best)',
            'expected_size': 16 * 1024**3,
        }
    }
    
    results = {}
    total_size = 0
    total_expected = 0
    
    for model_key, model_info in models.items():
        model_path = models_dir / model_key
        
        if model_path.exists():
            actual_size = sum(
                f.stat().st_size
                for f in model_path.rglob('*')
                if f.is_file()
            )
            
            percentage = (actual_size / model_info['expected_size']) * 100
            
            results[model_key] = {
                'name': model_info['name'],
                'path': model_path,
                'actual_size': actual_size,
                'expected_size': model_info['expected_size'],
                'percentage': percentage,
                'downloaded': actual_size == model_info['expected_size']
            }
            
            total_size += actual_size
            total_expected += model_info['expected_size']
        else:
            results[model_key] = {
                'name': model_info['name'],
                'path': model_path,
                'actual_size': 0,
                'expected_size': model_info['expected_size'],
                'percentage': 0,
                'downloaded': False
            }
            total_expected += model_info['expected_size']
    
    return results, total_size, total_expected


def format_size(bytes_size):
    """Format bytes to human-readable size."""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes_size < 1024:
            return f"{bytes_size:.2f} {unit}"
        bytes_size /= 1024
    return f"{bytes_size:.2f} TB"


def print_progress(results, total_size, total_expected):
    """Print progress in a formatted way."""
    print("\n" + "="*80)
    print("📊 EEYORE MODELS DOWNLOAD PROGRESS")
    print("="*80 + "\n")
    
    for model_key, info in results.items():
        status = "✓ DOWNLOADED" if info['downloaded'] else "⏳ DOWNLOADING"
        
        # Create progress bar
        bar_length = 40
        filled = int(bar_length * info['percentage'] / 100)
        bar = '█' * filled + '░' * (bar_length - filled)
        
        print(f"{info['name']}")
        print(f"  {status}")
        print(f"  [{bar}] {info['percentage']:.1f}%")
        print(f"  {format_size(info['actual_size'])} / {format_size(info['expected_size'])}")
        print()
    
    print("-"*80)
    total_percentage = (total_size / total_expected) * 100
    bar_length = 50
    filled = int(bar_length * total_percentage / 100)
    bar = '█' * filled + '░' * (bar_length - filled)
    
    print(f"TOTAL: [{bar}] {total_percentage:.1f}%")
    print(f"{format_size(total_size)} / {format_size(total_expected)}")
    print("="*80 + "\n")
    
    # Time estimate
    if total_size > 0 and total_percentage < 100:
        elapsed_estimate = 5  # Rough estimate
        rate = total_size / elapsed_estimate
        remaining_size = total_expected - total_size
        remaining_time = remaining_size / rate if rate > 0 else 0
        
        hours = int(remaining_time // 3600)
        minutes = int((remaining_time % 3600) // 60)
        
        print(f"⏱️  Estimated time remaining: {hours}h {minutes}m")
        print(f"   (Download speed varies based on internet connection)")


def main():
    parser = argparse.ArgumentParser(
        description='Monitor Eeyore model download progress'
    )
    
    parser.add_argument(
        '--watch',
        action='store_true',
        help='Continuously watch progress (updates every 5 seconds)'
    )
    
    args = parser.parse_args()
    
    if args.watch:
        print("👀 Watching model downloads (Ctrl+C to stop)...")
        try:
            while True:
                results, total_size, total_expected = get_model_info()
                print_progress(results, total_size, total_expected)
                time.sleep(5)
        except KeyboardInterrupt:
            print("\n✋ Stopped watching\n")
    else:
        results, total_size, total_expected = get_model_info()
        print_progress(results, total_size, total_expected)


if __name__ == '__main__':
    main()
