#!/usr/bin/env python3
"""
Quick validation script to check project structure and files
Can run without installing dependencies
"""

import os
import sys
import yaml
import ast
from pathlib import Path

def check_yaml_files():
    """Check if YAML config files are valid"""
    print("\n" + "="*60)
    print("Validating Configuration Files")
    print("="*60)
    
    config_files = [
        'config/qc_config.yaml',
        'config/model_config.yaml'
    ]
    
    all_valid = True
    for config_file in config_files:
        try:
            with open(config_file, 'r') as f:
                yaml.safe_load(f)
            print(f"✓ {config_file} - Valid YAML")
        except Exception as e:
            print(f"✗ {config_file} - Error: {e}")
            all_valid = False
    
    return all_valid

def check_project_structure():
    """Check if required directories exist"""
    print("\n" + "="*60)
    print("Validating Project Structure")
    print("="*60)
    
    required_dirs = [
        'data/raw', 'data/processed', 'data/features', 'data/qc_results',
        'src/qc', 'src/variant', 'src/features', 'src/models', 'src/utils',
        'pipelines/qc_pipeline', 'pipelines/qc_pipeline/modules',
        'scripts', 'config', 'notebooks', 'tests', 'docs'
    ]
    
    all_exist = True
    for dir_name in required_dirs:
        if os.path.exists(dir_name):
            print(f"✓ {dir_name}/ - Exists")
        else:
            print(f"✗ {dir_name}/ - Missing")
            all_exist = False
    
    return all_exist

def check_key_files():
    """Check if key files exist"""
    print("\n" + "="*60)
    print("Validating Key Files")
    print("="*60)
    
    key_files = [
        'README.md',
        '.gitignore',
        'requirements.txt',
        'environment.yml',
        'pipelines/qc_pipeline/Snakefile',
        'pipelines/qc_pipeline/main.nf',
        'pipelines/qc_pipeline/nextflow.config',
        'src/qc/alignment_qc.py',
        'src/qc/coverage_analysis.py',
        'src/variant/clinvar_parser.py',
        'src/variant/gnomad_parser.py',
        'src/variant/variant_merger.py',
        'src/features/feature_extractor.py',
        'src/models/train_classifier.py',
        'scripts/download_clinvar.sh',
        'scripts/download_gnomad.sh',
        'scripts/test_qc_pipeline.sh'
    ]
    
    all_exist = True
    for file_path in key_files:
        if os.path.exists(file_path):
            print(f"✓ {file_path} - Exists")
        else:
            print(f"✗ {file_path} - Missing")
            all_exist = False
    
    return all_exist

def check_python_syntax():
    """Check Python syntax for key scripts"""
    print("\n" + "="*60)
    print("Validating Python Syntax")
    print("="*60)
    
    python_files = [
        'src/qc/alignment_qc.py',
        'src/qc/coverage_analysis.py',
        'src/variant/clinvar_parser.py',
        'src/variant/gnomad_parser.py',
        'src/variant/variant_merger.py',
        'src/variant/variant_utils.py',
        'src/features/feature_extractor.py',
        'src/models/variant_classifier.py',
        'src/models/train_classifier.py'
    ]
    
    all_valid = True
    for py_file in python_files:
        if not os.path.exists(py_file):
            print(f"? {py_file} - File not found, skipping")
            continue
        
        try:
            with open(py_file, 'r') as f:
                code = f.read()
            ast.parse(code)
            print(f"✓ {py_file} - Valid syntax")
        except SyntaxError as e:
            print(f"✗ {py_file} - Syntax error at line {e.lineno}: {e.msg}")
            all_valid = False
        except Exception as e:
            print(f"? {py_file} - Could not check: {e}")
    
    return all_valid

def check_shell_scripts():
    """Check if shell scripts are executable"""
    print("\n" + "="*60)
    print("Validating Shell Scripts")
    print("="*60)
    
    shell_scripts = [
        'scripts/download_clinvar.sh',
        'scripts/download_gnomad.sh',
        'scripts/test_qc_pipeline.sh',
        'scripts/install_dependencies.sh'
    ]
    
    all_good = True
    for script in shell_scripts:
        if os.path.exists(script):
            if os.access(script, os.X_OK):
                print(f"✓ {script} - Executable")
            else:
                print(f"? {script} - Exists but not executable (run: chmod +x {script})")
        else:
            print(f"✗ {script} - Missing")
            all_good = False
    
    return all_good

def main():
    print("\n" + "="*60)
    print("GenomicAI Project Validation")
    print("="*60)
    print("\nThis script validates project structure without requiring dependencies.")
    print("It does NOT test if tools (Snakemake, Nextflow) are installed.")
    
    results = {
        'config': check_yaml_files(),
        'structure': check_project_structure(),
        'files': check_key_files(),
        'python': check_python_syntax(),
        'scripts': check_shell_scripts()
    }
    
    print("\n" + "="*60)
    print("Validation Summary")
    print("="*60)
    
    for check_name, passed in results.items():
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{status} - {check_name.title()} check")
    
    all_passed = all(results.values())
    
    if all_passed:
        print("\n✓ All validation checks passed!")
        print("\nNext steps:")
        print("1. Install dependencies: ./scripts/install_dependencies.sh")
        print("2. Set up conda environment: conda env create -f environment.yml")
        print("3. Test pipelines: ./scripts/test_qc_pipeline.sh")
        return 0
    else:
        print("\n✗ Some validation checks failed. Please fix errors above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
