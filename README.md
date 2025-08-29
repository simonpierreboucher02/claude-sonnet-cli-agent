# Unified Claude Chat Agent
**Author:** Simon-Pierre Boucher
A professional, production-ready chat interface that supports all Claude models from Anthropic, including beta versions. Features a beautiful CLI experience, comprehensive export capabilities, and advanced configuration management.

## ✨ Features

- **All Claude Models**: Support for Claude 3.7 Sonnet, Claude Sonnet 4, and their beta versions
- **Beta Model Support**: Enhanced 128k output and 1M context window capabilities
- **Beautiful CLI**: Legendary user experience with colored output, progress indicators, and auto-completion
- **File Inclusion**: Include file contents in conversations using `{filename}` syntax
- **Multiple Export Formats**: JSON, TXT, Markdown, HTML, CSV with privacy filtering
- **Advanced Configuration**: Model switching, parameter tuning, and environment variable support
- **Persistent History**: Automatic conversation backup and restore
- **Interactive Commands**: Comprehensive slash command system
- **Professional Architecture**: Modular design with proper error handling and logging

## 🚀 Quick Start

### Installation

```bash
# Clone or download the project
cd claudesonnet

# Install dependencies
pip install -r requirements.txt

# Set your Anthropic API key (optional - can be entered interactively)
export ANTHROPIC_API_KEY=your_api_key_here
```

### Basic Usage

```bash
# Start interactive chat with default model
python main.py --agent-id my-agent

# List all available agents
python main.py --list

# Use a specific model
python main.py --agent-id my-agent --model claude-sonnet-4-beta-1m

# Export conversation
python main.py --agent-id my-agent --export html
```

## 🎯 Supported Models

| Model | Name | Context Window | Max Output | Special Features |
|-------|------|---------------|------------|------------------|
| `claude-3-7-sonnet-20250219` | Claude 3.7 Sonnet | 200K tokens | 128K tokens | Standard model |
| `claude-sonnet-4-20250514` | Claude Sonnet 4 | 200K tokens | 64K tokens | Enhanced capabilities |
| `claude-3-7-sonnet-beta-128k` | Claude 3.7 Beta 128k | 200K tokens | 128K tokens | Enhanced output |
| `claude-sonnet-4-beta-1m` | Claude Sonnet 4 Beta 1M | 1M tokens | 64K tokens | Extended context |

## 📚 Commands Reference

### Chat Commands
- `/help` - Show comprehensive help
- `/history [n]` - Show last n messages
- `/search <term>` - Search conversation history
- `/clear` - Clear conversation history

### Model & Configuration
- `/models` - List available models
- `/switch <model>` - Switch to different model
- `/config` - Show current configuration
- `/config edit` - Interactive configuration editor
- `/stats` - Show conversation statistics

### File & Export
- `/files` - List files available for inclusion
- `/export <format>` - Export conversation
  - Formats: `json`, `txt`, `md`, `html`, `csv`, `all`
  - Options: `no-metadata`, `no-timestamps`, `privacy`, `compress`
- `/info [agent]` - Show agent information

## 📁 File Inclusion

Include file contents in your conversations using the `{filename}` syntax:

```
Analyze this code: {main.py}
Review the configuration: {config.yaml}
```

**Supported file types**: Python, JavaScript, TypeScript, Java, C/C++, Go, Rust, HTML, CSS, JSON, YAML, Markdown, and many more.

## 🛠️ Configuration

### Environment Variables

```bash
export CLAUDE_MODEL=claude-sonnet-4-beta-1m
export CLAUDE_TEMPERATURE=0.7
export CLAUDE_MAX_TOKENS=4000
export CLAUDE_SYSTEM_PROMPT="You are a helpful assistant."
export CLAUDE_STREAM=true
export CLAUDE_COLOR_OUTPUT=true
```

### Interactive Configuration

Use `/config edit` in the chat interface for guided configuration setup.

## 📤 Export Formats

### JSON Export
Complete conversation data with metadata, statistics, and configuration.

### HTML Export
Beautiful, responsive HTML with syntax highlighting and professional styling.

### Markdown Export
Clean Markdown format perfect for documentation and sharing.

### Text Export
Simple plain text format with timestamps and statistics.

### CSV Export
Structured data format for analysis and processing.

### Privacy Mode
Automatically filter sensitive data like emails, phone numbers, and API keys.

## 🏗️ Architecture

```
claudesonnet/
├── agent.py          # Unified Claude agent implementation
├── config.py         # Configuration management
├── export.py         # Export functionality
├── main.py           # CLI interface
├── utils.py          # Utility functions
└── requirements.txt  # Dependencies
```

## 🔧 Advanced Usage

### Model Switching
```bash
# Switch models during conversation
/switch claude-sonnet-4-beta-1m
/switch 2  # Use model number from /models list
```

### Batch Export
```bash
# Export in all formats
python main.py --agent-id my-agent --export all

# Export with privacy filtering
/export html privacy no-metadata
```

### Configuration Override
```bash
# Override specific parameters
python main.py --agent-id my-agent --temperature 0.3 --max-tokens 2000 --no-stream
```

## 🔒 Security Features

- **API Key Protection**: Secure storage with gitignore integration
- **Privacy Mode**: Automatic sensitive data filtering in exports
- **Input Validation**: Comprehensive parameter validation
- **Error Handling**: Graceful error recovery and logging

## 🎨 CLI Features

- **Colored Output**: Beautiful, readable interface with proper fallbacks
- **Auto-completion**: Tab completion for commands and options
- **Command History**: Persistent command history with readline support
- **Progress Indicators**: Visual feedback for long operations
- **Graceful Interruption**: Proper Ctrl+C handling

## 🐛 Troubleshooting

### Common Issues

**Import Errors**: Ensure all dependencies are installed:
```bash
pip install -r requirements.txt
```

**API Key Issues**: Set your API key:
```bash
export ANTHROPIC_API_KEY=your_key_here
```

**Permission Errors**: Check file permissions and directory access.

### Debug Mode

Enable verbose logging by setting:
```bash
export CLAUDE_LOG_LEVEL=DEBUG
```

## 📄 License

This project is provided as-is for educational and development purposes.

## 🤝 Contributing

Contributions welcome! Please ensure code follows the established patterns and includes appropriate documentation.

---

**Built with ❤️ for the Claude community**
