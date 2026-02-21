<div align="center">

# Claude Sonnet CLI Agent

<img src="https://img.shields.io/badge/Claude-Sonnet%204-orange?style=for-the-badge&logo=anthropic&logoColor=white" alt="Claude Sonnet 4"/>
<img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10+"/>
<img src="https://img.shields.io/badge/License-MIT-22c55e?style=for-the-badge" alt="MIT License"/>
<img src="https://img.shields.io/badge/Version-1.0.0-8b5cf6?style=for-the-badge" alt="Version 1.0.0"/>
<img src="https://img.shields.io/badge/Status-Production%20Ready-22c55e?style=for-the-badge" alt="Production Ready"/>

<br/>

<img src="https://img.shields.io/badge/Streaming-Enabled-0ea5e9?style=flat-square&logo=lightning&logoColor=white" alt="Streaming"/>
<img src="https://img.shields.io/badge/Context%20Window-1M%20tokens-f59e0b?style=flat-square" alt="1M Context"/>
<img src="https://img.shields.io/badge/Max%20Output-128K%20tokens-ec4899?style=flat-square" alt="128K Output"/>
<img src="https://img.shields.io/badge/Models-4%20Supported-6366f1?style=flat-square" alt="4 Models"/>
<img src="https://img.shields.io/badge/Export%20Formats-6-14b8a6?style=flat-square" alt="6 Export Formats"/>
<img src="https://img.shields.io/badge/File%20Types-20%2B-f97316?style=flat-square" alt="20+ File Types"/>

<br/>

<img src="https://img.shields.io/badge/Anthropic%20API-Compliant-00c7b7?style=flat-square&logo=anthropic" alt="Anthropic API"/>
<img src="https://img.shields.io/badge/CLI-Interactive-4ade80?style=flat-square&logo=gnometerminal&logoColor=white" alt="Interactive CLI"/>
<img src="https://img.shields.io/badge/Async-Support-818cf8?style=flat-square" alt="Async Support"/>
<img src="https://img.shields.io/badge/Auto--Complete-Readline-fbbf24?style=flat-square" alt="Readline Auto-Complete"/>
<img src="https://img.shields.io/badge/Backup-Auto%20Save-34d399?style=flat-square" alt="Auto Backup"/>
<img src="https://img.shields.io/badge/Privacy-Mode%20Included-f43f5e?style=flat-square" alt="Privacy Mode"/>

<br/><br/>

**A professional, production-ready CLI agent supporting all Claude Sonnet models from Anthropic —
Claude 3.7 Sonnet, Claude Sonnet 4, and beta versions with extended context windows up to 1M tokens.**

<br/>

[Features](#-features) •
[Installation](#-installation) •
[Quick Start](#-quick-start) •
[Models](#-supported-models) •
[Commands](#-commands-reference) •
[File Inclusion](#-file-inclusion) •
[Configuration](#-configuration) •
[Export](#-export-formats) •
[Architecture](#-architecture) •
[Security](#-security) •
[Troubleshooting](#-troubleshooting) •
[Authors](#-authors) •
[License](#-license)

</div>

---

## Overview

| Metric | Value |
|--------|-------|
| Supported Models | 4 (Claude 3.7 Sonnet, Claude Sonnet 4 + betas) |
| Max Context Window | 1,000,000 tokens |
| Max Output Tokens | 128,000 tokens |
| Export Formats | 6 (JSON, HTML, Markdown, TXT, CSV, All) |
| Supported File Types | 20+ (Python, JS, TS, Go, Rust, Java, C/C++, YAML, JSON, etc.) |
| History Retention | 1,000 messages (configurable) |
| Backup Retention | 30 days (configurable) |
| Python Version | 3.10+ |
| Dependencies | 3 (requests, PyYAML, colorama) |
| License | MIT |

---

## Features

### Core Capabilities

| Feature | Description |
|---------|-------------|
| **Multi-Model Support** | Full support for Claude 3.7 Sonnet, Claude Sonnet 4, and all beta variants |
| **Streaming Responses** | Real-time token streaming for immediate feedback |
| **Extended Context** | Up to 1M tokens context window with beta models |
| **Extended Output** | Up to 128K tokens output with beta models |
| **File Inclusion** | Embed any source file into your prompt using `{filename}` syntax |
| **Persistent History** | Conversation history survives restarts with incremental backup |
| **Multi-Format Export** | Export sessions to JSON, HTML, Markdown, TXT, CSV |
| **Slash Commands** | Full interactive command system with tab auto-completion |
| **Config Management** | Per-agent YAML configuration with environment variable overrides |
| **Colored Output** | Beautiful terminal UI via colorama |
| **Privacy Mode** | Redact sensitive data before export |
| **Signal Handling** | Graceful shutdown on SIGINT (Ctrl+C) |
| **Async Support** | asyncio-compatible architecture |
| **Logging** | Configurable file and console logging with API call tracing |

---

## Installation

### Prerequisites

- Python 3.10 or higher
- An [Anthropic API key](https://console.anthropic.com/)

### 1. Clone the repository

```bash
git clone https://github.com/simonpierreboucher02/claude-sonnet-cli-agent.git
cd claude-sonnet-cli-agent
```

### 2. Create and activate a virtual environment (recommended)

```bash
python -m venv venv
source venv/bin/activate        # macOS / Linux
venv\Scripts\activate           # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

**Dependencies:**

| Package | Version | Purpose |
|---------|---------|---------|
| `requests` | ≥ 2.31.0 | HTTP calls to Anthropic API |
| `PyYAML` | ≥ 6.0.1 | YAML config file parsing |
| `colorama` | ≥ 0.4.6 | Cross-platform colored terminal output |

### 4. Set your API key

```bash
export ANTHROPIC_API_KEY=your_api_key_here
```

Or enter it interactively when the agent starts.

---

## Quick Start

```bash
# Start an interactive chat session
python main.py --agent-id my-agent

# List all existing agents
python main.py --list

# Use a specific model
python main.py --agent-id my-agent --model claude-sonnet-4-20250514

# Use the 1M context beta model
python main.py --agent-id my-agent --model claude-sonnet-4-beta-1m

# Export a conversation to HTML
python main.py --agent-id my-agent --export html

# Export to all formats at once
python main.py --agent-id my-agent --export all --output ./exports/

# Open config editor for an agent
python main.py --agent-id my-agent --config
```

---

## Supported Models

| Model ID | Display Name | Context Window | Max Output | Beta Features |
|----------|-------------|----------------|------------|---------------|
| `claude-3-7-sonnet-20250219` | Claude 3.7 Sonnet | 200K tokens | 128K tokens | None |
| `claude-sonnet-4-20250514` | Claude Sonnet 4 | 200K tokens | 64K tokens | None |
| `claude-3-7-sonnet-beta-128k` | Claude 3.7 Sonnet Beta 128k | 200K tokens | 128K tokens | Extended output |
| `claude-sonnet-4-beta-1m` | Claude Sonnet 4 Beta 1M | 1M tokens | 64K tokens | Long context |

**Model Selection Guide:**

```
Need longest context?        → claude-sonnet-4-beta-1m       (1M token window)
Need longest output?         → claude-3-7-sonnet-beta-128k   (128K output)
Need latest stable model?    → claude-sonnet-4-20250514
Need best price/performance? → claude-3-7-sonnet-20250219
```

---

## Commands Reference

All commands are available in the interactive session via the `/` prefix.

### Chat & History

| Command | Description |
|---------|-------------|
| `/help` | Show the full help menu |
| `/history [n]` | Display the last `n` messages (default: all) |
| `/search <term>` | Search through conversation history |
| `/clear` | Clear the current conversation history |

### Model & Configuration

| Command | Description |
|---------|-------------|
| `/models` | List all available Claude models with specs |
| `/switch <model-id>` | Switch to a different model mid-session |
| `/config` | Display current agent configuration |
| `/config edit` | Open the interactive configuration editor |
| `/stats` | Show session statistics (messages, tokens, time) |

### Files & Export

| Command | Description |
|---------|-------------|
| `/files` | List files available for inclusion in the current directory |
| `/export <format>` | Export conversation (`json`, `txt`, `md`, `html`, `csv`, `all`) |
| `/info [agent-id]` | Show detailed info for an agent |

### Session Control

| Command | Description |
|---------|-------------|
| `Ctrl+C` | Gracefully exit the session (history auto-saved) |
| `Ctrl+D` | Exit the session |

---

## File Inclusion

Embed the contents of any local file directly into your message using curly-brace syntax:

```
Analyze this Python file: {main.py}
Compare these two configs: {config.yaml} and {config.prod.yaml}
Review my code: {src/utils.py}
```

The agent will read the file, detect its language, wrap it in a fenced code block with syntax highlighting metadata, and inject it into your prompt before sending it to the API.

### Supported File Types

| Category | Extensions |
|----------|-----------|
| **Python** | `.py`, `.pyw` |
| **JavaScript / TypeScript** | `.js`, `.ts`, `.jsx`, `.tsx` |
| **Systems Languages** | `.c`, `.cpp`, `.h`, `.hpp`, `.rs`, `.go` |
| **JVM Languages** | `.java`, `.kt`, `.scala` |
| **Web** | `.html`, `.css`, `.scss`, `.sass` |
| **Data / Config** | `.json`, `.yaml`, `.yml`, `.toml`, `.ini`, `.env` |
| **Markup / Docs** | `.md`, `.rst`, `.txt` |
| **Shell** | `.sh`, `.bash`, `.zsh`, `.fish` |
| **Other** | `.sql`, `.xml`, `.dockerfile` |

**Limits:** Maximum file size is 2 MB by default (configurable via `max_file_size_mb`).

---

## Configuration

### Environment Variables

All configuration options can be set via environment variables:

```bash
export ANTHROPIC_API_KEY=your_key_here       # Required: Anthropic API key
export CLAUDE_MODEL=claude-sonnet-4-beta-1m  # Default model to use
export CLAUDE_TEMPERATURE=0.7                # Sampling temperature (0.0–1.0)
export CLAUDE_MAX_TOKENS=4000                # Max tokens per response
export CLAUDE_SYSTEM_PROMPT="You are..."     # Default system prompt
export CLAUDE_STREAM=true                    # Enable streaming responses
export CLAUDE_COLOR_OUTPUT=true              # Enable colored terminal output
export CLAUDE_LOG_LEVEL=INFO                 # Logging level (DEBUG, INFO, WARNING, ERROR)
```

### Configuration Parameters (`AgentConfig`)

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | str | `claude-sonnet-4-20250514` | Active Claude model |
| `temperature` | float | `1.0` | Sampling temperature |
| `max_tokens` | int | model default | Max response tokens |
| `max_history_size` | int | `1000` | Max messages in history |
| `stream` | bool | `true` | Enable streaming |
| `system_prompt` | str | `"You are a helpful AI assistant."` | System-level instructions |
| `top_p` | float | `1.0` | Nucleus sampling probability |
| `color_output` | bool | `true` | Colored terminal output |
| `auto_save` | bool | `true` | Auto-save history on exit |
| `backup_retention_days` | int | `30` | Days to keep backups |
| `max_file_size_mb` | int | `2` | Max file size for inclusion |
| `default_export_format` | str | `html` | Default export format |
| `include_metadata_in_exports` | bool | `true` | Include metadata in exports |
| `log_level` | str | `INFO` | Logging verbosity |
| `log_to_file` | bool | `true` | Write logs to file |
| `log_api_calls` | bool | `true` | Log API requests |

### Interactive Config Editor

Use `/config edit` in any session to launch a guided configuration wizard directly in your terminal — no need to manually edit YAML files.

---

## Export Formats

Each export preserves the full conversation with timestamps, model info, token counts, and optional metadata.

| Format | Extension | Description | Best For |
|--------|-----------|-------------|----------|
| **JSON** | `.json` | Full structured data with all metadata | Programmatic processing |
| **HTML** | `.html` | Responsive styled web page | Sharing, presentations |
| **Markdown** | `.md` | Clean plain-text format | Documentation, GitHub |
| **TXT** | `.txt` | Raw plain text | Logging, grep |
| **CSV** | `.csv` | Tabular format with one row per message | Spreadsheet analysis |
| **All** | multiple | Exports all formats at once | Complete archive |

### Privacy Mode

Append `--privacy` to any export command to automatically redact:

- API keys and tokens
- Email addresses
- Phone numbers
- IP addresses
- Configurable regex patterns

---

## Architecture

```
claude-sonnet-cli-agent/
│
├── main.py          # CLI entry point — LegendaryCLI class, argparse, REPL loop
├── agent.py         # Core agent — UnifiedClaudeAgent, API calls, streaming, history
├── config.py        # Configuration — AgentConfig dataclass, ConfigManager, YAML I/O
├── export.py        # Export engine — ConversationExporter, ExportOptions, 6 formats
├── utils.py         # Utilities — ColorHelper, FileHelper, BackupManager, ProgressIndicator
├── requirements.txt # Python dependencies
│
└── agents/          # Per-agent data directories (created at runtime)
    └── <agent-id>/
        ├── history.json      # Conversation history
        ├── config.yaml       # Agent-specific config
        ├── agent.log         # API and session logs
        └── backups/          # Incremental conversation backups
```

### Module Responsibilities

| Module | Class / Functions | Responsibility |
|--------|------------------|----------------|
| `main.py` | `LegendaryCLI` | CLI interface, argument parsing, REPL, signal handling |
| `agent.py` | `UnifiedClaudeAgent` | API calls, streaming, history, file inclusion |
| `config.py` | `AgentConfig`, `ConfigManager` | Dataclass config, YAML read/write, env var overrides |
| `export.py` | `ConversationExporter`, `ExportOptions` | Multi-format export, privacy mode |
| `utils.py` | `ColorHelper`, `FileHelper`, `BackupManager`, `ProgressIndicator` | Terminal colors, file I/O, backups, spinners |

### Data Flow

```
User Input
    │
    ▼
LegendaryCLI (main.py)
    │   ├─ Command parsing (/switch, /export, ...)
    │   └─ File inclusion resolution ({filename})
    │
    ▼
UnifiedClaudeAgent (agent.py)
    │   ├─ History management
    │   ├─ Config application
    │   └─ Anthropic API request (streaming or batch)
    │
    ▼
Anthropic Messages API
    │
    ▼
Response (streamed token-by-token or batch)
    │
    ▼
ColorHelper → Terminal display
BackupManager → history.json + backups/
```

---

## Security

| Feature | Description |
|---------|-------------|
| **API Key Protection** | Key read from env var or secure prompt, never logged to disk |
| **Privacy Mode** | Regex-based redaction of PII and secrets before export |
| **Input Validation** | Agent ID sanitization, file path validation, size limits |
| **Error Handling** | Full exception capture with retry logic on transient API errors |
| **Log Sanitization** | API keys stripped from log files automatically |
| **No Telemetry** | Zero external data collection beyond the Anthropic API |

---

## Troubleshooting

### Common Issues

| Error | Cause | Fix |
|-------|-------|-----|
| `ModuleNotFoundError` | Missing dependencies | `pip install -r requirements.txt` |
| `AuthenticationError` | Invalid or missing API key | `export ANTHROPIC_API_KEY=...` |
| `PermissionError` | Cannot write to agents directory | Check directory permissions |
| `TimeoutError` | Request timed out (large context) | Reduce history size or switch model |
| `UnicodeDecodeError` | Binary file included | Only include text/source files |
| Colors not showing | Windows without ANSI support | `export CLAUDE_COLOR_OUTPUT=false` |

### Debug Mode

Enable verbose logging:

```bash
export CLAUDE_LOG_LEVEL=DEBUG
python main.py --agent-id my-agent
```

Logs are written to `agents/<agent-id>/agent.log` for post-session review.

### Reset an Agent

```bash
rm -rf agents/my-agent
python main.py --agent-id my-agent    # Fresh start
```

---

## Contributing

Contributions are welcome! Here is how to get started:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Commit your changes: `git commit -m "feat: add my feature"`
4. Push to the branch: `git push origin feature/my-feature`
5. Open a Pull Request

### Commit Convention

This project follows [Conventional Commits](https://www.conventionalcommits.org/):

```
feat:     New feature
fix:      Bug fix
docs:     Documentation update
refactor: Code refactor with no behavior change
test:     Adding or updating tests
chore:    Build, CI, or dependency update
```

---

## Authors

<table>
<tr>
<td align="center" width="50%">

### Simon-Pierre Boucher

**Lead Developer & Project Owner**

[![Email](https://img.shields.io/badge/Email-spbou4%40protonmail.com-6D4AFF?style=flat-square&logo=protonmail&logoColor=white)](mailto:spbou4@protonmail.com)
[![Website](https://img.shields.io/badge/Website-spboucher.ai-0ea5e9?style=flat-square&logo=safari&logoColor=white)](https://www.spboucher.ai)
[![GitHub](https://img.shields.io/badge/GitHub-simonpierreboucher02-181717?style=flat-square&logo=github)](https://github.com/simonpierreboucher02)

*AI Engineer, researcher, and builder of production-ready LLM tooling.*

</td>
<td align="center" width="50%">

### Claude Sonnet 4.6

**AI Co-Author & Documentation**

[![Anthropic](https://img.shields.io/badge/By-Anthropic-00c7b7?style=flat-square&logo=anthropic&logoColor=white)](https://www.anthropic.com)
[![Model](https://img.shields.io/badge/Model-claude--sonnet--4--6-f97316?style=flat-square)](https://www.anthropic.com/claude)

*README written in collaboration with Claude Sonnet 4.6 — Anthropic's AI assistant.*

</td>
</tr>
</table>

---

## License

```
MIT License

Copyright (c) 2025 Simon-Pierre Boucher

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

<div align="center">

Made with dedication by **[Simon-Pierre Boucher](https://www.spboucher.ai)** in collaboration with **Claude Sonnet 4.6**

[![Stars](https://img.shields.io/github/stars/simonpierreboucher02/claude-sonnet-cli-agent?style=social)](https://github.com/simonpierreboucher02/claude-sonnet-cli-agent/stargazers)
[![Forks](https://img.shields.io/github/forks/simonpierreboucher02/claude-sonnet-cli-agent?style=social)](https://github.com/simonpierreboucher02/claude-sonnet-cli-agent/network/members)
[![Issues](https://img.shields.io/github/issues/simonpierreboucher02/claude-sonnet-cli-agent?style=social)](https://github.com/simonpierreboucher02/claude-sonnet-cli-agent/issues)

</div>
