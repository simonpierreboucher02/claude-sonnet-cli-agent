# 🎼 Unified Claude Sonnet CLI Agent  

**👨‍💻 Author: Simon-Pierre Boucher**  

<div align="center">  

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)  
![Anthropic](https://img.shields.io/badge/Anthropic-API-green?logo=anthropic&logoColor=white)  
![License](https://img.shields.io/badge/License-MIT-yellow)  
![Version](https://img.shields.io/badge/Version-1.0.0-purple)  

**A professional, production-ready CLI agent supporting all Claude Sonnet models from Anthropic**  
*Claude 3.7 Sonnet, Claude Sonnet 4, and beta versions with extended context windows*  

[✨ Features](#-features) • [⚙️ Installation](#-installation) • [🚀 Quick Start](#-quick-start) • [🎯 Supported Models](#-supported-models) • [📚 Commands](#-commands-reference) • [📁 File Inclusion](#-file-inclusion) • [🛠️ Configuration](#-configuration) • [📤 Export Formats](#-export-formats) • [🏗️ Architecture](#-architecture) • [🔒 Security](#-security-features) • [🐛 Troubleshooting](#-troubleshooting) • [📄 License](#-license) • [🤝 Contributing](#-contributing)  

</div>  

---

## ✨ Features  

- 🔹 **All Claude Models**: Claude 3.7 Sonnet, Claude Sonnet 4, and betas  
- 🔹 **Beta Support**: 128K+ output, 1M context window  
- 🎨 **Beautiful CLI**: Colors, progress indicators, auto-completion  
- 📁 **File Inclusion**: `{filename}` syntax  
- 📤 **Multi-format Export**: JSON, TXT, Markdown, HTML, CSV  
- ⚙️ **Advanced Config**: Model switching, parameters, environment variable support  
- 💬 **Persistent History**: Auto backup & restore  
- 🛠️ **Interactive Commands**: Slash command system  
- 🏗️ **Modular Architecture**: Error handling & logging  

---

## ⚙️ Installation  

Clone the repository:  
```bash
git clone https://github.com/simonpierreboucher02/claude-sonnet-cli-agent.git
cd claude-sonnet-cli-agent
```

Create and activate a virtual environment (recommended):  
```bash
python -m venv venv
source venv/bin/activate
```

Install dependencies:  
```bash
pip install -r requirements.txt
```

Set your Anthropic API key (optional, can also be entered interactively):  
```bash
export ANTHROPIC_API_KEY=your_api_key_here
```  

---

## 🚀 Quick Start  

### Start interactive chat  
```bash
python main.py --agent-id my-agent
```  

### List all available agents  
```bash
python main.py --list
```  

### Use a specific model  
```bash
python main.py --agent-id my-agent --model claude-sonnet-4-beta-1m
```  

### Export conversation  
```bash
python main.py --agent-id my-agent --export html
```  

---

## 🎯 Supported Models  

| Model | Context Window | Max Output | Features |
|-------|----------------|------------|----------|
| `claude-3-7-sonnet-20250219` | 200K | 64K | Standard |
| `claude-sonnet-4-20250514` | 200K | 64K | Enhanced |
| `claude-3-7-sonnet-beta-128k` | 200K | 128K | Extended output |
| `claude-sonnet-4-beta-1m` | 1M | 64K | Long context |  

---

## 📚 Commands Reference  

### Chat Commands  
- `/help` → Show help  
- `/history [n]` → Show last messages  
- `/search <term>` → Search history  
- `/clear` → Clear history  

### Model & Config  
- `/models` → List models  
- `/switch <model>` → Switch model  
- `/config` → Current config  
- `/config edit` → Edit config  
- `/stats` → Show stats  

### File & Export  
- `/files` → List files  
- `/export <format>` → Export (json, txt, md, html, csv, all)  
- `/info [agent]` → Show agent info  

---

## 📁 File Inclusion  

```
Analyze: {main.py}  
Review config: {config.yaml}  
```  

Supported: Python, JS, TS, Java, C/C++, Go, Rust, HTML, CSS, JSON, YAML, Markdown, etc.  

---

## 🛠️ Configuration  

### Environment Vars  
```bash
export CLAUDE_MODEL=claude-sonnet-4-beta-1m
export CLAUDE_TEMPERATURE=0.7
export CLAUDE_MAX_TOKENS=4000
export CLAUDE_SYSTEM_PROMPT="You are a helpful assistant."
export CLAUDE_STREAM=true
export CLAUDE_COLOR_OUTPUT=true
```  

### Interactive Config  
Use `/config edit` in chat.  

---

## 📤 Export Formats  

- **JSON** → full data & metadata  
- **HTML** → responsive styled UI  
- **Markdown** → clean docs  
- **TXT** → plain text  
- **CSV** → structured  
- **Privacy Mode** → filter sensitive data  

---

## 🏗️ Architecture  

```
claude-sonnet-cli-agent/
├── agent.py
├── config.py
├── export.py
├── main.py
├── utils.py
└── requirements.txt
```  

---

## 🔒 Security Features  

- 🔑 API key protection  
- 🛡️ Privacy mode  
- ✅ Input validation  
- 📜 Error handling & logging  

---

## 🐛 Troubleshooting  

- ❌ Import errors → `pip install -r requirements.txt`  
- 🔑 API key issues → `export ANTHROPIC_API_KEY=...`  
- 🔐 Permission errors → check directories  

Debug mode:  
```bash
export CLAUDE_LOG_LEVEL=DEBUG
```  

---

## 📄 License  

MIT License — professional & educational use.  

---

## 🤝 Contributing  

Contributions welcome!  

---

**2025-08-29**  
*Université Laval*  
