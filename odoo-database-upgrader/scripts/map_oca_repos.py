#!/usr/bin/env python3
"""Map installed OCA modules to their repository names.

Usage:
    python3 map_oca_repos.py <oca_base_path> <module1> [module2 ...]

Example:
    python3 map_oca_repos.py /opt/OCA/v18 l10n_es account_lock_date_update partner_firstname

Outputs JSON with repos_needed and not_found.
"""
import json
import subprocess
import sys


def build_oca_module_index(oca_base_path):
    result = subprocess.run(
        ["find", oca_base_path, "-maxdepth", "3",
         "-name", "__manifest__.py", "-printf", "%h\n"],
        capture_output=True, text=True
    )
    index = {}
    for module_dir in result.stdout.strip().splitlines():
        parts = module_dir.rstrip("/").split("/")
        module_name = parts[-1]
        repo_name = parts[-2]
        index[module_name] = repo_name
    return index


def map_oca_modules_to_repos(installed_modules, oca_index):
    repos_needed = {}
    not_found = []
    for module in installed_modules:
        repo = oca_index.get(module)
        if repo:
            repos_needed.setdefault(repo, []).append(module)
        else:
            not_found.append(module)
    return repos_needed, not_found


def main():
    if len(sys.argv) < 3:
        print(f"Usage: {sys.argv[0]} <oca_base_path> <module1> [module2 ...]", file=sys.stderr)
        sys.exit(1)

    oca_base = sys.argv[1]
    modules = sys.argv[2:]

    index = build_oca_module_index(oca_base)
    repos, not_found = map_oca_modules_to_repos(modules, index)

    result = {"repos_needed": repos, "not_found": not_found}
    print(json.dumps(result, indent=2))

    # Summary
    print(f"\nRepos OCA necesarios: {len(repos)}", file=sys.stderr)
    for repo, mods in sorted(repos.items()):
        print(f"  {repo} -> {', '.join(mods)}", file=sys.stderr)
    if not_found:
        print(f"\nModulos NO encontrados en OCA: {len(not_found)}", file=sys.stderr)
        for m in not_found:
            print(f"  ! {m}", file=sys.stderr)


if __name__ == "__main__":
    main()
