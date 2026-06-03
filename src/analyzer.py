"""Repository analyzer - extracts structure, languages, dependencies from a repo."""
import os
import json
import subprocess
from pathlib import Path
from collections import defaultdict

# Language detection by file extension
LANG_MAP = {
    '.py': 'Python', '.js': 'JavaScript', '.ts': 'TypeScript',
    '.jsx': 'React JSX', '.tsx': 'React TSX', '.go': 'Go',
    '.rs': 'Rust', '.java': 'Java', '.c': 'C', '.cpp': 'C++',
    '.h': 'C/C++ Header', '.rb': 'Ruby', '.php': 'PHP',
    '.swift': 'Swift', '.kt': 'Kotlin', '.scala': 'Scala',
    '.sh': 'Shell', '.bash': 'Bash', '.zsh': 'Zsh',
    '.html': 'HTML', '.css': 'CSS', '.scss': 'SCSS',
    '.vue': 'Vue', '.svelte': 'Svelte', '.dart': 'Dart',
    '.lua': 'Lua', '.r': 'R', '.m': 'Objective-C',
    '.ex': 'Elixir', '.exs': 'Elixir', '.erl': 'Erlang',
    '.hs': 'Haskell', '.clj': 'Clojure', '.ml': 'OCaml',
}

SKIP_DIRS = {
    '.git', 'node_modules', '__pycache__', '.venv', 'venv',
    'dist', 'build', '.next', '.nuxt', 'target', 'vendor',
    '.idea', '.vscode', '.eggs', '*.egg-info', '.tox',
    'coverage', '.coverage', '.mypy_cache', '.pytest_cache',
}

CONFIG_FILES = {
    'package.json': 'Node.js', 'requirements.txt': 'Python',
    'setup.py': 'Python', 'pyproject.toml': 'Python',
    'Pipfile': 'Python', 'Cargo.toml': 'Rust',
    'go.mod': 'Go', 'pom.xml': 'Java (Maven)',
    'build.gradle': 'Java (Gradle)', 'Gemfile': 'Ruby',
    'composer.json': 'PHP', 'pubspec.yaml': 'Dart',
    'CMakeLists.txt': 'C/C++ (CMake)', 'Makefile': 'Make',
    'Dockerfile': 'Docker', 'docker-compose.yml': 'Docker Compose',
    '.github/workflows': 'GitHub Actions',
}

LICENSE_FILES = ['LICENSE', 'LICENSE.md', 'LICENSE.txt', 'LICENCE', 'LICENCE.md']


def should_skip(name: str) -> bool:
    """Check if directory/file should be skipped."""
    if name in SKIP_DIRS:
        return True
    if name.startswith('.') and name not in {'.github', '.env.example'}:
        return True
    return False


def get_file_tree(path: str, max_depth: int = 4, prefix: str = '') -> str:
    """Generate a tree-like directory structure string."""
    lines = []
    entries = []
    try:
        for e in sorted(os.listdir(path)):
            if should_skip(e):
                continue
            full = os.path.join(path, e)
            entries.append((e, full, os.path.isdir(full)))
    except PermissionError:
        return ''

    for i, (name, full, is_dir) in enumerate(entries):
        connector = '└── ' if i == len(entries) - 1 else '├── '
        suffix = '/' if is_dir else ''
        lines.append(f'{prefix}{connector}{name}{suffix}')
        if is_dir and max_depth > 0:
            sub_prefix = prefix + ('    ' if i == len(entries) - 1 else '│   ')
            lines.append(get_file_tree(full, max_depth - 1, sub_prefix))

    return '\n'.join(lines)


def detect_languages(path: str) -> dict:
    """Detect languages and their approximate line counts."""
    lang_counts = defaultdict(int)
    for root, dirs, files in os.walk(path):
        dirs[:] = [d for d in dirs if not should_skip(d)]
        for f in files:
            ext = os.path.splitext(f)[1].lower()
            if ext in LANG_MAP:
                lang_counts[LANG_MAP[ext]] += 1
    # Sort by file count descending
    return dict(sorted(lang_counts.items(), key=lambda x: -x[1]))


def detect_build_tools(path: str) -> list:
    """Detect build tools and frameworks."""
    tools = []
    for cfg, tool in CONFIG_FILES.items():
        full = os.path.join(path, cfg)
        if os.path.exists(full) or os.path.isdir(full):
            tools.append(tool)
    return tools


def detect_license(path: str) -> str:
    """Detect license type from LICENSE file."""
    for lf in LICENSE_FILES:
        full = os.path.join(path, lf)
        if os.path.exists(full):
            try:
                with open(full, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read(500).upper()
                if 'MIT' in content:
                    return 'MIT'
                elif 'APACHE' in content:
                    return 'Apache 2.0'
                elif 'GPL' in content:
                    return 'GPL'
                elif 'BSD' in content:
                    return 'BSD'
                elif 'ISC' in content:
                    return 'ISC'
                elif 'MPL' in content:
                    return 'MPL 2.0'
                else:
                    return 'Custom'
            except Exception:
                pass
    return 'Not specified'


def read_key_files(path: str) -> dict:
    """Read key config files for context."""
    result = {}
    key_files = ['package.json', 'pyproject.toml', 'setup.py', 'Cargo.toml',
                 'go.mod', 'README.md', 'README.rst', '.env.example']
    for kf in key_files:
        full = os.path.join(path, kf)
        if os.path.exists(full):
            try:
                with open(full, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read(2000)
                result[kf] = content
            except Exception:
                pass
    return result


def extract_project_name(path: str, key_files: dict) -> str:
    """Extract project name from config files or directory name."""
    # Try package.json
    if 'package.json' in key_files:
        try:
            pkg = json.loads(key_files['package.json'])
            if 'name' in pkg:
                return pkg['name']
        except json.JSONDecodeError:
            pass
    # Try pyproject.toml
    if 'pyproject.toml' in key_files:
        import re
        m = re.search(r'name\s*=\s*["\']([^"\']+)', key_files['pyproject.toml'])
        if m:
            return m.group(1)
    # Fallback to directory name
    return os.path.basename(os.path.abspath(path))


def extract_description(key_files: dict) -> str:
    """Extract description from config files."""
    if 'package.json' in key_files:
        try:
            pkg = json.loads(key_files['package.json'])
            if 'description' in pkg:
                return pkg['description']
        except json.JSONDecodeError:
            pass
    if 'pyproject.toml' in key_files:
        import re
        m = re.search(r'description\s*=\s*["\']([^"\']+)', key_files['pyproject.toml'])
        if m:
            return m.group(1)
    return ''


def analyze_repo(path: str) -> dict:
    """Main analysis function. Returns a dict of repo metadata."""
    path = os.path.abspath(path)
    if not os.path.isdir(path):
        raise FileNotFoundError(f"Path not found: {path}")

    key_files = read_key_files(path)
    languages = detect_languages(path)
    build_tools = detect_build_tools(path)
    license_type = detect_license(path)
    tree = get_file_tree(path, max_depth=3)
    project_name = extract_project_name(path, key_files)
    description = extract_description(key_files)

    # Count files
    total_files = 0
    for root, dirs, files in os.walk(path):
        dirs[:] = [d for d in dirs if not should_skip(d)]
        total_files += len(files)

    return {
        'path': path,
        'project_name': project_name,
        'description': description,
        'languages': languages,
        'primary_language': list(languages.keys())[0] if languages else 'Unknown',
        'build_tools': build_tools,
        'license': license_type,
        'file_tree': tree,
        'total_files': total_files,
        'key_files': key_files,
    }
