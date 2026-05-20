#!/usr/bin/env python3
"""
Odoo Module Structure Analyzer

Analyzes Odoo module directory structure and generates a JSON report
with findings about module organization, file counts, and potential issues.
"""

import os
import json
import sys
from pathlib import Path
from typing import Dict, List, Any


class OdooModuleAnalyzer:
    """Analyzes Odoo module structure and organization."""

    EXPECTED_DIRS = {
        'models', 'views', 'security', 'controllers',
        'wizard', 'report', 'data', 'static'
    }

    REQUIRED_FILES = {
        '__init__.py',
        '__manifest__.py',
    }

    def __init__(self, module_path: str):
        self.module_path = Path(module_path)
        self.module_name = self.module_path.name
        self.findings = {
            'module_name': self.module_name,
            'path': str(self.module_path),
            'structure': {},
            'files': {},
            'issues': [],
            'warnings': [],
            'good_practices': []
        }

    def analyze(self) -> Dict[str, Any]:
        """Run complete analysis."""
        if not self.module_path.exists():
            raise FileNotFoundError(f"Module path not found: {self.module_path}")

        self._check_required_files()
        self._analyze_structure()
        self._analyze_manifest()
        self._count_files()
        self._check_naming_conventions()

        return self.findings

    def _check_required_files(self):
        """Check for required module files."""
        for filename in self.REQUIRED_FILES:
            file_path = self.module_path / filename
            if not file_path.exists():
                self.findings['issues'].append({
                    'severity': 'critical',
                    'category': 'structure',
                    'message': f"Missing required file: {filename}",
                    'location': str(self.module_path)
                })

    def _analyze_structure(self):
        """Analyze directory structure."""
        for item in self.module_path.iterdir():
            if item.is_dir() and not item.name.startswith('.'):
                self.findings['structure'][item.name] = {
                    'exists': True,
                    'expected': item.name in self.EXPECTED_DIRS
                }

                # Check for __init__.py in Python directories
                if item.name in ['models', 'controllers', 'wizard', 'report']:
                    init_file = item / '__init__.py'
                    if not init_file.exists():
                        self.findings['issues'].append({
                            'severity': 'high',
                            'category': 'structure',
                            'message': f"Missing __init__.py in {item.name}/ directory",
                            'location': str(item)
                        })

        # Check for unexpected directories
        for dir_name in self.findings['structure']:
            if not self.findings['structure'][dir_name]['expected']:
                self.findings['warnings'].append({
                    'severity': 'low',
                    'category': 'structure',
                    'message': f"Non-standard directory found: {dir_name}/",
                    'location': str(self.module_path / dir_name)
                })

    def _analyze_manifest(self):
        """Analyze __manifest__.py file."""
        manifest_file = self.module_path / '__manifest__.py'
        if not manifest_file.exists():
            return

        try:
            with open(manifest_file, 'r', encoding='utf-8') as f:
                content = f.read()
                # Basic validation (not executing for security)

                required_keys = ['name', 'version', 'depends', 'data']
                for key in required_keys:
                    if f"'{key}'" not in content and f'"{key}"' not in content:
                        self.findings['warnings'].append({
                            'severity': 'medium',
                            'category': 'manifest',
                            'message': f"Missing recommended key in manifest: {key}",
                            'location': str(manifest_file)
                        })

                # Check for description
                if "'description'" in content or '"description"' in content:
                    self.findings['good_practices'].append({
                        'category': 'manifest',
                        'message': 'Manifest includes description field'
                    })

        except Exception as e:
            self.findings['issues'].append({
                'severity': 'high',
                'category': 'manifest',
                'message': f"Error reading manifest: {str(e)}",
                'location': str(manifest_file)
            })

    def _count_files(self):
        """Count files by type."""
        file_counts = {
            'python': 0,
            'xml': 0,
            'javascript': 0,
            'css': 0,
            'csv': 0,
            'other': 0
        }

        for root, dirs, files in os.walk(self.module_path):
            # Skip hidden directories and __pycache__
            dirs[:] = [d for d in dirs if not d.startswith('.') and d != '__pycache__']

            for file in files:
                if file.startswith('.'):
                    continue

                ext = Path(file).suffix.lower()
                if ext == '.py':
                    file_counts['python'] += 1
                elif ext == '.xml':
                    file_counts['xml'] += 1
                elif ext == '.js':
                    file_counts['javascript'] += 1
                elif ext == '.css' or ext == '.scss':
                    file_counts['css'] += 1
                elif ext == '.csv':
                    file_counts['csv'] += 1
                else:
                    file_counts['other'] += 1

        self.findings['files'] = file_counts

        # Analyze file counts
        if file_counts['python'] > 0:
            self.findings['good_practices'].append({
                'category': 'structure',
                'message': f"Found {file_counts['python']} Python files"
            })

        if file_counts['xml'] == 0:
            self.findings['warnings'].append({
                'severity': 'low',
                'category': 'structure',
                'message': 'No XML files found - unusual for Odoo module',
                'location': str(self.module_path)
            })

    def _check_naming_conventions(self):
        """Check module naming conventions."""
        # Module name should be lowercase with underscores
        if not self.module_name.islower():
            self.findings['issues'].append({
                'severity': 'medium',
                'category': 'naming',
                'message': f"Module name should be lowercase: {self.module_name}",
                'location': str(self.module_path)
            })

        if '-' in self.module_name:
            self.findings['issues'].append({
                'severity': 'medium',
                'category': 'naming',
                'message': f"Module name should use underscores, not hyphens: {self.module_name}",
                'location': str(self.module_path)
            })

        if self.module_name.replace('_', '').isalnum():
            self.findings['good_practices'].append({
                'category': 'naming',
                'message': 'Module name follows naming conventions'
            })


def analyze_project(path: str, recursive: bool = False) -> List[Dict[str, Any]]:
    """
    Analyze one or more Odoo modules.

    Args:
        path: Path to module or parent directory containing modules
        recursive: If True, search for all modules in subdirectories

    Returns:
        List of analysis results for each module found
    """
    results = []
    path_obj = Path(path)

    if not path_obj.exists():
        raise FileNotFoundError(f"Path not found: {path}")

    # Check if path is a single module
    if (path_obj / '__manifest__.py').exists():
        analyzer = OdooModuleAnalyzer(str(path_obj))
        results.append(analyzer.analyze())
    elif recursive:
        # Search for modules recursively
        for manifest in path_obj.rglob('__manifest__.py'):
            module_path = manifest.parent
            # Skip if inside another module (nested structure)
            if not any(parent / '__manifest__.py' != manifest
                      for parent in manifest.parents
                      if (parent / '__manifest__.py').exists()):
                analyzer = OdooModuleAnalyzer(str(module_path))
                results.append(analyzer.analyze())
    else:
        # Treat as parent directory, analyze immediate children
        for item in path_obj.iterdir():
            if item.is_dir() and (item / '__manifest__.py').exists():
                analyzer = OdooModuleAnalyzer(str(item))
                results.append(analyzer.analyze())

    return results


def main():
    """CLI entry point."""
    if len(sys.argv) < 2:
        print("Usage: python analyze_structure.py <path> [--recursive]")
        print("  path: Path to Odoo module or directory containing modules")
        print("  --recursive: Search for modules recursively")
        sys.exit(1)

    path = sys.argv[1]
    recursive = '--recursive' in sys.argv

    try:
        results = analyze_project(path, recursive)

        if not results:
            print(f"No Odoo modules found in: {path}")
            sys.exit(1)

        # Output JSON results
        output = {
            'analyzed_path': path,
            'modules_found': len(results),
            'results': results
        }

        print(json.dumps(output, indent=2, ensure_ascii=False))

    except Exception as e:
        print(f"Error: {str(e)}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
