#!/usr/bin/env python3
"""
Test Eeyore without running the full model server.
Demonstrates the API format that would be used.
This is a quick smoke test to verify everything is set up correctly.
"""

import json
import subprocess
import sys
from pathlib import Path

repo_root = Path(__file__).parent.parent

def test_profile_loading():
    """Test: Can we load a profile?"""
    print("\n✅ Test 1: Loading profiles...")
    try:
        with open(repo_root / 'data' / 'datasets' / 'profile' / 'train.json', 'r') as f:
            profiles = json.load(f)
        print(f"   ✓ Loaded {len(profiles)} profiles")
        
        profile_data = json.loads(profiles[0]["profile"])
        print(f"\n   Sample profile:")
        print(f"   - Age: {profile_data.get('age')}")
        print(f"   - Depression: {profile_data.get('depression severity')}")
        print(f"   - Suicidal Ideation: {profile_data.get('suicidal ideation severity')}")
        return True
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False

def test_model_presence():
    """Test: Are all models downloaded?"""
    print("\n✅ Test 2: Checking model files...")
    try:
        models_dir = repo_root / 'data' / 'models'
        for model_name in ['sft', 'dpo_round1', 'dpo_round2']:
            model_path = models_dir / model_name
            if model_path.exists():
                size = sum(f.stat().st_size for f in model_path.rglob('*') if f.is_file())
                size_gb = size / (1024**3)
                print(f"   ✓ {model_name}: {size_gb:.1f} GB")
            else:
                print(f"   ✗ {model_name}: NOT FOUND")
                return False
        return True
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False

def test_dependencies():
    """Test: Are required libraries installed?"""
    print("\n✅ Test 3: Checking dependencies...")
    deps = ['transformers', 'torch', 'requests', 'flask', 'uvicorn', 'starlette', 'accelerate']
    missing = []
    
    for dep in deps:
        try:
            __import__(dep)
            print(f"   ✓ {dep}")
        except ImportError:
            print(f"   ✗ {dep} - MISSING")
            missing.append(dep)
    
    if missing:
        print(f"\n   To install missing: pip3 install {' '.join(missing)}")
        return False
    return True

def test_system_resources():
    """Test: Check system memory"""
    print("\n✅ Test 4: Checking system resources...")
    try:
        import psutil
        memory = psutil.virtual_memory()
        print(f"   Total Memory: {memory.total / (1024**3):.1f} GB")
        print(f"   Available: {memory.available / (1024**3):.1f} GB")
        print(f"   Used: {memory.percent}%")
        
        if memory.available / (1024**3) < 8:
            print(f"\n   ⚠️  WARNING: Less than 8GB available memory")
            print(f"      Running the 8B model may be slow on CPU")
        return True
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False

def main():
    print("\n" + "="*80)
    print("🚀 EEYORE - SETUP VERIFICATION")
    print("="*80)
    
    results = []
    results.append(("Profiles", test_profile_loading()))
    results.append(("Models Downloaded", test_model_presence()))
    results.append(("Dependencies", test_dependencies()))
    results.append(("System Resources", test_system_resources()))
    
    print("\n" + "="*80)
    print("📋 SUMMARY")
    print("="*80)
    for test_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status}: {test_name}")
    
    all_passed = all(r[1] for r in results)
    
    if all_passed:
        print("\n✅ All checks passed! System is ready.")
        print("\n🚀 Next steps:")
        print("   1. Terminal 1: python3 code/deploy_eeyore.py \\")
        print("                   --model data/models/dpo_round2 \\")
        print("                   --host 127.0.0.1 --port 6416")
        print("\n   2. Terminal 2 (after 60+ seconds for model to load):")
        print("                  python3 code/interact_with_patient.py")
        print("\n   Or for web interface:")
        print("                  python3 code/web_interface.py")
        print("                  Then open: http://localhost:5000")
    else:
        print("\n❌ Some checks failed. Please fix the issues above.")
        sys.exit(1)

if __name__ == "__main__":
    main()
