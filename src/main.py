"""README Generator CLI - Analyze a repo and generate a high-quality README."""
import argparse
import os
import sys

# Fix Windows console encoding for emoji support
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

# Allow running as module or script
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from analyzer import analyze_repo
from generator import generate_readme, clean_readme


def main():
    parser = argparse.ArgumentParser(
        prog='readme-gen',
        description='🔧 Generate high-quality README.md for any project using AI',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  readme-gen .                          # Analyze current directory
  readme-gen /path/to/repo              # Analyze specific path
  readme-gen . --provider anthropic     # Use Claude instead of GPT
  readme-gen . --provider local         # Use local Ollama
  readme-gen . --output MY_README.md    # Custom output filename
  readme-gen . --dry-run                # Show analysis without generating
        """
    )
    parser.add_argument('path', nargs='?', default='.',
                        help='Path to the repository (default: current directory)')
    parser.add_argument('--provider', '-p', default='openai',
                        choices=['openai', 'anthropic', 'local'],
                        help='LLM provider (default: openai)')
    parser.add_argument('--api-key', '-k', default=None,
                        help='API key (or set OPENAI_API_KEY / ANTHROPIC_API_KEY)')
    parser.add_argument('--model', '-m', default=None,
                        help='Model name (e.g., gpt-4o, claude-sonnet-4-20250514)')
    parser.add_argument('--output', '-o', default='README.md',
                        help='Output filename (default: README.md)')
    parser.add_argument('--dry-run', '-d', action='store_true',
                        help='Show analysis only, skip generation')
    parser.add_argument('--stdout', '-s', action='store_true',
                        help='Print to stdout instead of file')
    parser.add_argument('--force', '-f', action='store_true',
                        help='Overwrite existing README.md')

    args = parser.parse_args()

    # Analyze
    print(f"📂 Analyzing repository: {os.path.abspath(args.path)}")
    try:
        analysis = analyze_repo(args.path)
    except FileNotFoundError as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

    # Display analysis
    print(f"   Project: {analysis['project_name']}")
    print(f"   Language: {analysis['primary_language']}")
    print(f"   Languages: {', '.join(list(analysis['languages'].keys())[:5])}")
    print(f"   Tools: {', '.join(analysis['build_tools']) or 'None detected'}")
    print(f"   License: {analysis['license']}")
    print(f"   Files: {analysis['total_files']}")
    print()

    if args.dry_run:
        print("📋 File Tree:")
        print(analysis['file_tree'])
        print("\n✅ Dry run complete. No README generated.")
        return

    # Check for existing README
    output_path = os.path.join(args.path, args.output)
    if os.path.exists(output_path) and not args.force and not args.stdout:
        resp = input(f"⚠️  {args.output} already exists. Overwrite? [y/N] ")
        if resp.lower() != 'y':
            print("Aborted.")
            return

    # Generate
    print(f"🤖 Generating README using {args.provider}...")
    try:
        content = generate_readme(analysis, provider=args.provider,
                                  api_key=args.api_key, model=args.model)
    except Exception as e:
        print(f"❌ Generation failed: {e}")
        sys.exit(1)

    content = clean_readme(content)

    if args.stdout:
        print("\n" + "=" * 60)
        print(content)
        print("=" * 60)
    else:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content + '\n')
        print(f"✅ README generated: {output_path}")
        print(f"   Size: {len(content)} characters, {len(content.splitlines())} lines")


if __name__ == '__main__':
    main()
