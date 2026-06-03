# 🔧 readme-gen

> Generate high-quality README.md for any project using AI — in seconds.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9+-green.svg)](https://python.org)
[![CLI Tool](https://img.shields.io/badge/Type-CLI-orange.svg)](#)

Tired of writing READMEs from scratch? **readme-gen** analyzes your codebase and uses AI to generate a professional, comprehensive README.md — complete with badges, installation guides, usage examples, and more.

---

## ✨ Features

- 📂 **Smart Analysis** — Auto-detects languages, frameworks, build tools, and license
- 🤖 **Multi-LLM Support** — OpenAI GPT, Anthropic Claude, or local Ollama
- 🎨 **Beautiful Output** — Badges, emoji headers, code examples, structured sections
- ⚡ **Zero Config** — Works out of the box with any project
- 🔄 **CI-Friendly** — `--stdout` mode for pipeline integration
- 🛡️ **Safe** — `--dry-run` to preview analysis before generating

---

## 🚀 Quick Start

```bash
# Install
pip install -e .

# Generate README for current directory
readme-gen .

# That's it! ✅
```

---

## 📦 Installation

### From Source (Recommended)

```bash
git clone https://github.com/qclaw/readme-gen.git
cd readme-gen
pip install -e .
```

### Dependencies

```bash
pip install openai anthropic
```

---

## 🎯 Usage

### Basic

```bash
# Analyze current directory and generate README
readme-gen .

# Analyze a specific path
readme-gen /path/to/your/project
```

### Choose Your AI Provider

```bash
# OpenAI (default) — fast and high quality
readme-gen . --provider openai

# Anthropic Claude — great for technical docs
readme-gen . --provider anthropic

# Local Ollama — free, runs on your machine
readme-gen . --provider local
```

### Advanced Options

```bash
# Preview analysis without generating
readme-gen . --dry-run

# Print to stdout (for piping)
readme-gen . --stdout

# Custom output filename
readme-gen . --output DOCS.md

# Force overwrite existing README
readme-gen . --force

# Use a specific model
readme-gen . --model gpt-4o
```

---

## ⚙️ Configuration

Set your API key via environment variable:

```bash
# For OpenAI
export OPENAI_API_KEY="sk-..."

# For Anthropic
export ANTHROPIC_API_KEY="sk-ant-..."
```

Or pass it directly:

```bash
readme-gen . --api-key sk-...
```

---

## 📋 Generated Sections

The tool generates these README sections automatically:

| Section | Description |
|---------|-------------|
| 🏷️ Title & Description | Project name, badges, one-liner |
| ✨ Features | Key feature bullet list |
| ⚡ Quick Start | Get running in 60 seconds |
| 📦 Installation | Multiple install methods |
| 🎯 Usage | Code examples |
| ⚙️ Configuration | Env vars and config options |
| 📖 API Reference | API docs (if applicable) |
| 🤝 Contributing | How to contribute |
| 📄 License | License info |

---

## 🧪 Development

```bash
# Clone
git clone https://github.com/qclaw/readme-gen.git
cd readme-gen

# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest tests/ -v

# Lint
ruff check src/ tests/
```

---

## 🤝 Contributing

Contributions are welcome! Here's how:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing`)
5. Open a Pull Request

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

<div align="center">
  <sub>Built with ❤️ by <a href="https://github.com/qclaw">QClaw</a></sub>
</div>
