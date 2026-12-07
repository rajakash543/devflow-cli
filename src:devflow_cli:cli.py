import argparse
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path
from typing import List, Optional

from devflow_cli import __version__


def cmd_doctor(_args: argparse.Namespace) -> int:
    """Check local environment tools and repository readiness."""
    print(f"devflow-cli v{__version__} — Environment Diagnostics\n")
    print(f"OS:       {platform.system()} {platform.release()} ({platform.machine()})")
    print(f"Python:   {platform.python_version()} ({sys.executable})\n")

    tools = ["git", "docker", "node", "npm", "pytest", "ruff"]
    print("Installed Developer Tools:")
    for tool in tools:
        path = shutil.which(tool)
        status = f"OK ({path})" if path else "MISSING"
        print(f"  - {tool:<8} {status}")
    return 0


def cmd_env_check(args: argparse.Namespace) -> int:
    """Validate that required keys in .env.example exist in .env."""
    example_path = Path(args.example)
    env_path = Path(args.env)

    if not example_path.exists():
        print(f"Error: Template file '{example_path}' not found.", file=sys.stderr)
        return 1

    def parse_keys(filepath: Path) -> set[str]:
        keys = set()
        if not filepath.exists():
            return keys
        for line in filepath.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                keys.add(line.split("=", 1)[0].strip())
        return keys

    required_keys = parse_keys(example_path)
    present_keys = parse_keys(env_path)
    missing = sorted(required_keys - present_keys)

    if missing:
        print(f"Missing {len(missing)} required environment variable(s) in {env_path}:")
        for key in missing:
            print(f"  - {key}")
        return 1

    print(f"All {len(required_keys)} environment variable(s) verified in {env_path}.")
    return 0


def cmd_clean(args: argparse.Namespace) -> int:
    """Remove common Python and build cache directories."""
    targets = {"__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", "dist", "build"}
    root = Path(args.path).resolve()
    removed = 0

    for current_root, dirs, _files in os.walk(root):
        for d in list(dirs):
            if d in targets or d.endswith(".egg-info"):
                target_path = Path(current_root) / d
                if args.dry_run:
                    print(f"[dry-run] Would remove: {target_path}")
                else:
                    shutil.rmtree(target_path, ignore_errors=True)
                    print(f"Removed: {target_path}")
                removed += 1
                dirs.remove(d)

    print(f"\nDone. {'Found' if args.dry_run else 'Cleaned'} {removed} cache artifact(s).")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="devflow",
        description="Lightweight developer utility for environment checks, .env validation, and workspace cleanup.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # doctor
    doctor_p = subparsers.add_parser("doctor", help="Inspect local environment and installed dev tools")
    doctor_p.set_defaults(func=cmd_doctor)

    # env-check
    env_p = subparsers.add_parser("env-check", help="Validate .env against .env.example")
    env_p.add_argument("--example", default=".env.example", help="Path to template file (default: .env.example)")
    env_p.add_argument("--env", default=".env", help="Path to active env file (default: .env)")
    env_p.set_defaults(func=cmd_env_check)

    # clean
    clean_p = subparsers.add_parser("clean", help="Remove local build and cache directories")
    clean_p.add_argument("path", nargs="?", default=".", help="Target directory (default: current directory)")
    clean_p.add_argument("--dry-run", action="store_true", help="Preview directories without deleting")
    clean_p.set_defaults(func=cmd_clean)

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())