"""README Generator - Uses LLM to generate high-quality README content."""
import os
import json
import subprocess
import sys
from typing import Optional


def build_prompt(analysis: dict) -> str:
    """Build the LLM prompt from repo analysis."""
    lang_list = ', '.join(f'{k} ({v} files)' for k, v in list(analysis['languages'].items())[:8])
    tools_list = ', '.join(analysis['build_tools']) if analysis['build_tools'] else 'None detected'

    prompt = f"""You are an expert technical writer. Generate a high-quality README.md for this project.

## Project Info
- **Name:** {analysis['project_name']}
- **Description:** {analysis['description'] or '(No description found - infer from code structure)'}
- **Primary Language:** {analysis['primary_language']}
- **Languages:** {lang_list}
- **Build Tools:** {tools_list}
- **License:** {analysis['license']}
- **Total Files:** {analysis['total_files']}

## File Structure
```
{analysis['file_tree']}
```

## Key Config Files
"""
    for fname, content in list(analysis['key_files'].items())[:5]:
        # Truncate long content
        truncated = content[:800] + '...' if len(content) > 800 else content
        prompt += f"\n### {fname}\n```\n{truncated}\n```\n"

    prompt += """
## Requirements
Generate a complete README.md with these sections:
1. **Title & Description** - Project name with emoji, clear one-line description, badges (build, license, stars)
2. **Features** - Bullet list of key features (3-6 items)
3. **Quick Start** - Installation + basic usage in under 60 seconds
4. **Installation** - Step-by-step install instructions (include multiple methods if applicable)
5. **Usage** - Code examples showing common use cases
6. **Configuration** - Environment variables or config file options (if any)
7. **API Reference** - Brief API docs (if applicable)
8. **Contributing** - How to contribute
9. **License** - License badge and note

## Rules
- Write in English
- Use proper Markdown formatting
- Include realistic code examples based on the actual code structure
- Add appropriate emoji to section headers
- Keep it concise but comprehensive
- If no description is found, infer a compelling one from the file structure and dependencies
- Output ONLY the README content, no explanations

Generate the README.md now:"""
    return prompt


def generate_with_openai(prompt: str, api_key: str, model: str = 'gpt-4o-mini') -> str:
    """Generate README using OpenAI API."""
    try:
        import openai
        client = openai.OpenAI(api_key=api_key)
        resp = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "You are a technical documentation expert."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=3000,
        )
        return resp.choices[0].message.content
    except ImportError:
        print("Error: openai package not installed. Run: pip install openai")
        sys.exit(1)
    except Exception as e:
        print(f"OpenAI API error: {e}")
        sys.exit(1)


def generate_with_anthropic(prompt: str, api_key: str, model: str = 'claude-sonnet-4-20250514') -> str:
    """Generate README using Anthropic API."""
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=api_key)
        resp = client.messages.create(
            model=model,
            max_tokens=3000,
            messages=[
                {"role": "user", "content": prompt}
            ],
        )
        return resp.content[0].text
    except ImportError:
        print("Error: anthropic package not installed. Run: pip install anthropic")
        sys.exit(1)
    except Exception as e:
        print(f"Anthropic API error: {e}")
        sys.exit(1)


def generate_with_local(prompt: str) -> str:
    """Generate README using local LLM (Ollama)."""
    try:
        result = subprocess.run(
            ['ollama', 'run', 'llama3', prompt],
            capture_output=True, text=True, timeout=120
        )
        if result.returncode == 0:
            return result.stdout.strip()
        else:
            print(f"Ollama error: {result.stderr}")
            sys.exit(1)
    except FileNotFoundError:
        print("Error: Ollama not found. Install from https://ollama.ai")
        sys.exit(1)
    except subprocess.TimeoutExpired:
        print("Error: Ollama request timed out")
        sys.exit(1)


def generate_readme(analysis: dict, provider: str = 'openai',
                    api_key: Optional[str] = None, model: Optional[str] = None) -> str:
    """Generate README content using the specified LLM provider."""
    prompt = build_prompt(analysis)

    if provider == 'openai':
        key = api_key or os.environ.get('OPENAI_API_KEY', '')
        if not key:
            print("Error: Set OPENAI_API_KEY env var or pass --api-key")
            sys.exit(1)
        return generate_with_openai(prompt, key, model or 'gpt-4o-mini')
    elif provider == 'anthropic':
        key = api_key or os.environ.get('ANTHROPIC_API_KEY', '')
        if not key:
            print("Error: Set ANTHROPIC_API_KEY env var or pass --api-key")
            sys.exit(1)
        return generate_with_anthropic(prompt, key, model or 'claude-sonnet-4-20250514')
    elif provider == 'local':
        return generate_with_local(prompt)
    else:
        print(f"Unknown provider: {provider}. Use: openai, anthropic, local")
        sys.exit(1)


def clean_readme(content: str) -> str:
    """Clean up LLM output to get pure README markdown."""
    # Remove wrapping code fences if present
    lines = content.strip().split('\n')
    if lines and lines[0].startswith('```'):
        lines = lines[1:]
    if lines and lines[-1].strip() == '```':
        lines = lines[:-1]
    return '\n'.join(lines).strip()
