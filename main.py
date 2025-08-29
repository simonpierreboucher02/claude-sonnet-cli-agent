#!/usr/bin/env python3
"""
Unified Claude Chat Agent - Main CLI Interface

This is the main entry point for the Unified Claude Chat Agent system.
Features a professional, user-friendly command-line interface with advanced
capabilities and beautiful output formatting.

Features:
- Interactive chat with all Claude models (including beta versions)
- Model switching and configuration management
- Conversation export in multiple formats
- File inclusion and processing
- Advanced command system with auto-completion
- Beautiful colored output with progress indicators
- Comprehensive help and documentation
- Agent management and statistics
- Backup and restore functionality

Usage Examples:
    python main.py --agent-id my-agent
    python main.py --list
    python main.py --agent-id my-agent --model claude-sonnet-4-beta-1m
    python main.py --agent-id my-agent --export html --output exports/
"""

import os
import sys
import argparse
import asyncio
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
import readline
import signal

# Import our modules
from agent import UnifiedClaudeAgent
from config import AgentConfig, ConfigManager
from export import ConversationExporter, ExportOptions
from utils import (
    ColorHelper, FileHelper, BackupManager, ProgressIndicator,
    format_timestamp, validate_agent_id, get_system_info
)


class LegendaryCLI:
    """Main CLI interface for the Unified Claude Agent"""
    
    def __init__(self):
        """Initialize the CLI"""
        self.colors = ColorHelper()
        self.agent: Optional[UnifiedClaudeAgent] = None
        self.exporter: Optional[ConversationExporter] = None
        
        # Setup signal handling
        signal.signal(signal.SIGINT, self._handle_interrupt)
        
        # Command history for readline
        self.history_file = Path.home() / ".claude_agent_history"
        self._setup_readline()
        
        # Display banner
        self._show_banner()
    
    def _setup_readline(self):
        """Setup readline for command history and auto-completion"""
        try:
            # Load command history
            if self.history_file.exists():
                readline.read_history_file(str(self.history_file))
            
            # Set history length
            readline.set_history_length(1000)
            
            # Setup auto-completion
            readline.set_completer(self._command_completer)
            readline.parse_and_bind("tab: complete")
            
        except Exception as e:
            print(f"Warning: Could not setup readline: {e}")
    
    def _command_completer(self, text: str, state: int) -> Optional[str]:
        """Auto-completion for commands"""
        commands = [
            '/help', '/history', '/search', '/stats', '/config', '/export', '/clear',
            '/files', '/info', '/quit', '/models', '/switch', '/backup', '/restore'
        ]
        
        matches = [cmd for cmd in commands if cmd.startswith(text)]
        
        try:
            return matches[state]
        except IndexError:
            return None
    
    def _handle_interrupt(self, signum, frame):
        """Handle Ctrl+C interrupt"""
        print(f"\n{self.colors.yellow('Use /quit to exit properly')}")
    
    def _show_banner(self):
        """Display the application banner"""
        banner = f"""
{self.colors.bright_cyan('╔══════════════════════════════════════════════════════════════════════╗')}
{self.colors.bright_cyan('║')}                                                                      {self.colors.bright_cyan('║')}
{self.colors.bright_cyan('║')}              {self.colors.bright_blue('🤖 UNIFIED CLAUDE CHAT AGENT 🚀')}                    {self.colors.bright_cyan('║')}
{self.colors.bright_cyan('║')}                                                                      {self.colors.bright_cyan('║')}
{self.colors.bright_cyan('║')}              {self.colors.bright_green('Professional AI Chat Interface')}                     {self.colors.bright_cyan('║')}
{self.colors.bright_cyan('║')}                                                                      {self.colors.bright_cyan('║')}
{self.colors.bright_cyan('║')}  {self.colors.white('✨ All Claude Models')} {self.colors.dim('|')} {self.colors.white('📁 File Inclusion')} {self.colors.dim('|')} {self.colors.white('📊 Export')} {self.colors.dim('|')} {self.colors.white('⚙️ Advanced Config')}  {self.colors.bright_cyan('║')}
{self.colors.bright_cyan('║')}                                                                      {self.colors.bright_cyan('║')}
{self.colors.bright_cyan('╚══════════════════════════════════════════════════════════════════════╝')}

{self.colors.cyan('Type')} {self.colors.bright_blue('/help')} {self.colors.cyan('for commands or start chatting!')}
        """
        print(banner)
    
    def _show_model_selection(self) -> str:
        """Show interactive model selection"""
        print(f"\n{self.colors.bright_blue('Available Claude Models:')}")
        print(f"{self.colors.dim('─' * 80)}")
        
        models = list(UnifiedClaudeAgent.SUPPORTED_MODELS.items())
        
        for i, (model_id, info) in enumerate(models, 1):
            name = info["name"]
            description = info["description"]
            is_beta = info.get("beta_header") is not None
            beta_tag = f" {self.colors.bright_yellow('[BETA]')}" if is_beta else ""
            context = info.get("context_window", 200000)
            max_output = info.get("max_output_tokens", 4096)
            
            print(f"{self.colors.bright_white(f'{i}.')} {self.colors.cyan(name)}{beta_tag}")
            print(f"   {self.colors.dim(description)}")
            print(f"   {self.colors.dim(f'Context: {context:,} tokens | Output: {max_output:,} tokens')}")
            print()
        
        while True:
            try:
                choice = input(f"{self.colors.cyan('Select model (1-'+ str(len(models)) + '): ')}")
                if not choice:
                    return "claude-sonnet-4-20250514"  # Default
                
                index = int(choice) - 1
                if 0 <= index < len(models):
                    return models[index][0]
                else:
                    print(f"{self.colors.error('Invalid selection. Please try again.')}")
            except (ValueError, KeyboardInterrupt):
                return "claude-sonnet-4-20250514"  # Default
    
    def _show_agent_info(self, agent_id: str):
        """Display detailed agent information"""
        try:
            agents = UnifiedClaudeAgent.list_agents()
            agent_info = next((a for a in agents if a["id"] == agent_id), None)
            
            if not agent_info:
                print(f"{self.colors.error(f'Agent {agent_id} not found')}")
                return
            
            print(f"\n{self.colors.bright_cyan('─' * 60)}")
            print(f"{self.colors.bright_white(f'Agent Information: {agent_id}')}")
            print(f"{self.colors.bright_cyan('─' * 60)}")
            
            model_name = agent_info.get('model', 'Unknown')
            model_info = UnifiedClaudeAgent.SUPPORTED_MODELS.get(model_name, {})
            display_name = model_info.get('name', model_name)
            
            print(f"{self.colors.cyan('Model:')} {display_name}")
            print(f"{self.colors.cyan('Messages:')} {agent_info.get('message_count', 0):,}")
            print(f"{self.colors.cyan('History Size:')} {agent_info.get('history_size', 0):,} bytes")
            
            if agent_info.get('created_at'):
                created = format_timestamp(agent_info['created_at'])
                print(f"{self.colors.cyan('Created:')} {created}")
            
            if agent_info.get('updated_at'):
                updated = format_timestamp(agent_info['updated_at'])
                print(f"{self.colors.cyan('Last Updated:')} {updated}")
            
            print(f"{self.colors.cyan('Path:')} {agent_info['path']}")
            
            # Show model-specific info
            if model_info:
                print(f"\n{self.colors.bright_blue('Model Details:')}")
                print(f"{self.colors.dim('Description:')} {model_info.get('description', 'N/A')}")
                print(f"{self.colors.dim('Context Window:')} {model_info.get('context_window', 0):,} tokens")
                print(f"{self.colors.dim('Max Output:')} {model_info.get('max_output_tokens', 0):,} tokens")
                
                if model_info.get('beta_header'):
                    print(f"{self.colors.dim('Beta Feature:')} {model_info['beta_header']}")
            
            print()
            
        except Exception as e:
            print(f"{self.colors.error(f'Error displaying agent info: {e}')}")
    
    def _list_agents(self):
        """List all available agents"""
        try:
            agents = UnifiedClaudeAgent.list_agents()
            
            if not agents:
                print(f"{self.colors.warning('No agents found')}")
                return
            
            print(f"\n{self.colors.bright_blue('Available Agents:')}")
            print(f"{self.colors.dim('─' * 100)}")
            
            # Table header
            header = f"{self.colors.bold('ID'):<25} {self.colors.bold('Model'):<30} {self.colors.bold('Messages'):<10} {self.colors.bold('Updated'):<20}"
            print(header)
            print(f"{self.colors.dim('─' * 100)}")
            
            for agent in agents:
                agent_id = agent['id']
                model = agent.get('model', 'unknown')
                model_info = UnifiedClaudeAgent.SUPPORTED_MODELS.get(model, {})
                model_name = model_info.get('name', model)
                messages = agent.get('message_count', 0)
                
                updated = agent.get('updated_at', 'Unknown')
                if updated != 'Unknown':
                    try:
                        updated = format_timestamp(updated, "%m/%d %H:%M")
                    except:
                        pass
                
                # Color coding based on activity
                if messages > 0:
                    id_color = self.colors.bright_green
                else:
                    id_color = self.colors.dim
                
                print(f"{id_color(agent_id):<25} {model_name:<30} {messages:<10} {updated:<20}")
            
            print()
            
        except Exception as e:
            print(f"{self.colors.error(f'Error listing agents: {e}')}")
    
    def _interactive_config(self):
        """Interactive configuration setup"""
        if not self.agent:
            print(f"{self.colors.error('No agent loaded')}")
            return
        
        print(f"\n{self.colors.bright_blue('Interactive Configuration')}")
        print(f"{self.colors.dim('Press Enter to keep current values')}")
        print()
        
        config = self.agent.config
        updates = {}
        
        # Temperature
        current_temp = config.temperature
        temp_input = input(f"{self.colors.cyan('Temperature')} (0.0-2.0) [{current_temp}]: ").strip()
        if temp_input:
            try:
                temp = float(temp_input)
                if 0.0 <= temp <= 2.0:
                    updates['temperature'] = temp
                else:
                    print(f"{self.colors.warning('Temperature must be between 0.0 and 2.0')}")
            except ValueError:
                print(f"{self.colors.warning('Invalid temperature value')}")
        
        # System prompt
        current_prompt = config.system_prompt or "You are a helpful AI assistant."
        print(f"{self.colors.cyan('System Prompt')} [{len(current_prompt)} chars]:")
        prompt_input = input("").strip()
        if prompt_input:
            updates['system_prompt'] = prompt_input
        
        # Max tokens
        current_tokens = config.max_tokens
        tokens_input = input(f"{self.colors.cyan('Max Tokens')} [{current_tokens}]: ").strip()
        if tokens_input:
            try:
                tokens = int(tokens_input)
                if tokens > 0:
                    updates['max_tokens'] = tokens
                else:
                    print(f"{self.colors.warning('Max tokens must be positive')}")
            except ValueError:
                print(f"{self.colors.warning('Invalid max tokens value')}")
        
        # Streaming
        current_stream = config.stream
        stream_input = input(f"{self.colors.cyan('Enable Streaming')} (y/n) [{'y' if current_stream else 'n'}]: ").strip().lower()
        if stream_input in ['y', 'yes', 'true']:
            updates['stream'] = True
        elif stream_input in ['n', 'no', 'false']:
            updates['stream'] = False
        
        # Apply updates
        if updates:
            self.agent.validate_and_update_config(updates)
            print(f"{self.colors.success('Configuration updated')}")
        else:
            print(f"{self.colors.info('No changes made')}")
    
    def _handle_export_command(self, args: List[str]):
        """Handle export command"""
        if not self.agent:
            print(f"{self.colors.error('No agent loaded')}")
            return
        
        if not args:
            print(f"{self.colors.warning('Usage: /export <format> [options]')}")
            print(f"{self.colors.dim('Formats: json, txt, md, html, csv, all')}")
            return
        
        format_type = args[0].lower()
        
        # Export options
        options = ExportOptions()
        
        # Parse additional options
        if 'no-metadata' in args:
            options.include_metadata = False
        if 'no-timestamps' in args:
            options.include_timestamps = False
        if 'privacy' in args:
            options.privacy_mode = True
        if 'compress' in args:
            options.compress_output = True
        
        try:
            if not self.exporter:
                export_dir = self.agent.base_dir / "exports"
                self.exporter = ConversationExporter(export_dir)
            
            config = self.agent.config.to_dict()
            messages = self.agent.messages
            stats = self.agent.get_statistics()
            
            if format_type == 'all':
                formats = ['json', 'txt', 'md', 'html', 'csv']
                results = self.exporter.batch_export(
                    self.agent.agent_id, config, messages, stats, formats, options
                )
                
                print(f"{self.colors.success('Exported to multiple formats:')}")
                for fmt, path in results.items():
                    if not path.startswith('ERROR'):
                        print(f"  {fmt.upper()}: {path}")
                    else:
                        print(f"  {self.colors.error(f'{fmt.upper()}: {path}')}")
            
            else:
                # Single format export
                if format_type == 'json':
                    path = self.exporter.export_json(self.agent.agent_id, config, messages, stats, options)
                elif format_type == 'txt':
                    path = self.exporter.export_txt(self.agent.agent_id, config, messages, stats, options)
                elif format_type in ['md', 'markdown']:
                    path = self.exporter.export_markdown(self.agent.agent_id, config, messages, stats, options)
                elif format_type == 'html':
                    path = self.exporter.export_html(self.agent.agent_id, config, messages, stats, options)
                elif format_type == 'csv':
                    path = self.exporter.export_csv(self.agent.agent_id, config, messages, stats, options)
                else:
                    print(f"{self.colors.error(f'Unsupported format: {format_type}')}")
                    return
                
                print(f"{self.colors.success(f'Exported to: {path}')}")
        
        except Exception as e:
            print(f"{self.colors.error(f'Export failed: {e}')}")
    
    def _handle_command(self, user_input: str) -> bool:
        """
        Handle slash commands
        
        Returns:
            True to continue, False to quit
        """
        parts = user_input[1:].split()
        if not parts:
            return True
        
        command = parts[0].lower()
        args = parts[1:]
        
        if command == 'help':
            self._show_help()
        
        elif command == 'history':
            limit = 10
            if args:
                try:
                    limit = int(args[0])
                except ValueError:
                    print(f"{self.colors.error('Invalid number')}")
                    return True
            
            if not self.agent or not self.agent.messages:
                print(f"{self.colors.warning('No conversation history')}")
                return True
            
            recent = self.agent.messages[-limit:]
            print(f"\n{self.colors.bright_blue(f'Last {len(recent)} messages:')}")
            print(f"{self.colors.dim('─' * 60)}")
            
            for msg in recent:
                timestamp = format_timestamp(msg.get('timestamp', ''), '%H:%M:%S')
                role = msg['role']
                content = msg['content'][:100] + ('...' if len(msg['content']) > 100 else '')
                
                role_color = self.colors.cyan if role == 'user' else self.colors.green
                print(f"{self.colors.dim(f'[{timestamp}]')} {role_color(role.upper())}: {content}")
            print()
        
        elif command == 'search':
            if not args:
                print(f"{self.colors.warning('Usage: /search <term>')}")
                return True
            
            if not self.agent:
                print(f"{self.colors.error('No agent loaded')}")
                return True
            
            search_term = ' '.join(args)
            results = self.agent.search_history(search_term, limit=10)
            
            if not results:
                print(f"{self.colors.warning(f'No matches found for: {search_term}')}")
            else:
                print(f"\n{self.colors.bright_blue(f'Found {len(results)} matches:')}")
                print(f"{self.colors.dim('─' * 60)}")
                
                for result in results:
                    msg = result['message']
                    timestamp = format_timestamp(msg.get('timestamp', ''), '%H:%M:%S')
                    role = msg['role']
                    preview = result['preview']
                    
                    role_color = self.colors.cyan if role == 'user' else self.colors.green
                    print(f"{self.colors.dim(f'[{timestamp}]')} {role_color(role.upper())}: {preview}")
                print()
        
        elif command == 'stats':
            if not self.agent:
                print(f"{self.colors.error('No agent loaded')}")
                return True
            
            stats = self.agent.get_statistics()
            model_info = stats.get('model_info', {})
            
            print(f"\n{self.colors.bright_blue('Conversation Statistics:')}")
            print(f"{self.colors.dim('─' * 50)}")
            
            print(f"{self.colors.cyan('Model:')} {model_info.get('name', 'Unknown')}")
            print(f"{self.colors.cyan('Total Messages:')} {stats['total_messages']:,}")
            print(f"{self.colors.cyan('User Messages:')} {stats['user_messages']:,}")
            print(f"{self.colors.cyan('Assistant Messages:')} {stats['assistant_messages']:,}")
            print(f"{self.colors.cyan('Total Characters:')} {stats['total_characters']:,}")
            print(f"{self.colors.cyan('Average Length:')} {stats['average_message_length']:,}")
            
            if stats['first_message']:
                print(f"{self.colors.cyan('First Message:')} {stats['first_message']}")
                print(f"{self.colors.cyan('Last Message:')} {stats['last_message']}")
                print(f"{self.colors.cyan('Duration:')} {stats['conversation_duration']}")
            
            print()
        
        elif command == 'config':
            if not self.agent:
                print(f"{self.colors.error('No agent loaded')}")
                return True
            
            if args and args[0] == 'edit':
                self._interactive_config()
            else:
                # Show current config
                config = self.agent.config
                model_info = self.agent.get_model_info()
                
                print(f"\n{self.colors.bright_blue('Current Configuration:')}")
                print(f"{self.colors.dim('─' * 50)}")
                
                print(f"{self.colors.cyan('Model:')} {model_info.get('name', config.model)}")
                print(f"{self.colors.cyan('Temperature:')} {config.temperature}")
                print(f"{self.colors.cyan('Max Tokens:')} {config.max_tokens:,}")
                print(f"{self.colors.cyan('Streaming:')} {'Yes' if config.stream else 'No'}")
                print(f"{self.colors.cyan('System Prompt:')} {len(config.system_prompt or '')} chars")
                
                if model_info.get('beta_header'):
                    print(f"{self.colors.cyan('Beta Feature:')} {model_info['beta_header']}")
                
                print(f"\n{self.colors.dim('Use /config edit to modify settings')}")
                print()
        
        elif command == 'export':
            self._handle_export_command(args)
        
        elif command == 'clear':
            if self.agent:
                confirm = input(f"{self.colors.yellow('Clear conversation history? (y/N): ')}").strip().lower()
                if confirm in ['y', 'yes']:
                    self.agent.clear_history()
                    print(f"{self.colors.success('Conversation history cleared')}")
            else:
                print(f"{self.colors.error('No agent loaded')}")
        
        elif command == 'files':
            file_helper = FileHelper(UnifiedClaudeAgent.SUPPORTED_EXTENSIONS)
            search_paths = [
                Path('.'), Path('src'), Path('lib'), Path('scripts'),
                Path('data'), Path('documents'), Path('files')
            ]
            
            files = file_helper.find_files(search_paths, recursive=True)
            
            if not files:
                print(f"{self.colors.warning('No supported files found')}")
            else:
                print(f"\n{self.colors.bright_blue('Available Files for Inclusion:')}")
                print(f"{self.colors.dim('─' * 60)}")
                
                for file_path in files[:20]:  # Show first 20
                    info = file_helper.get_file_info(file_path)
                    size_human = info.get("size_human", "Unknown")
                    print(f"{self.colors.cyan(str(file_path))} {self.colors.dim(f'({size_human})')}")
                
                if len(files) > 20:
                    print(f"{self.colors.dim(f'... and {len(files) - 20} more files')}")
                
                print(f"\n{self.colors.info('Use {filename} in messages to include file content')}")
                print()
        
        elif command == 'info':
            if args:
                agent_id = args[0]
            elif self.agent:
                agent_id = self.agent.agent_id
            else:
                print(f"{self.colors.error('No agent specified')}")
                return True
            
            self._show_agent_info(agent_id)
        
        elif command == 'models':
            print(f"\n{self.colors.bright_blue('Available Models:')}")
            print(f"{self.colors.dim('─' * 80)}")
            
            for model_id, info in UnifiedClaudeAgent.SUPPORTED_MODELS.items():
                name = info["name"]
                is_beta = info.get("beta_header") is not None
                beta_tag = f" {self.colors.bright_yellow('[BETA]')}" if is_beta else ""
                context = info.get("context_window", 200000)
                
                current = ""
                if self.agent and self.agent.config.model == model_id:
                    current = f" {self.colors.bright_green('[CURRENT]')}"
                
                print(f"{self.colors.cyan(name)}{beta_tag}{current}")
                print(f"  {self.colors.dim(f'ID: {model_id}')}")
                print(f"  {self.colors.dim(f'Context: {context:,} tokens')}")
                print()
        
        elif command == 'switch':
            if not args:
                print(f"{self.colors.warning('Usage: /switch <model-name-or-number>')}")
                self._show_available_models_for_switch()
                return True
            
            if not self.agent:
                print(f"{self.colors.error('No agent loaded')}")
                return True
            
            model_arg = ' '.join(args)
            
            # Try to find model by name or ID
            target_model = None
            models = list(UnifiedClaudeAgent.SUPPORTED_MODELS.items())
            
            # Try exact match first
            if model_arg in UnifiedClaudeAgent.SUPPORTED_MODELS:
                target_model = model_arg
            else:
                # Try partial name match
                for model_id, info in models:
                    if model_arg.lower() in info["name"].lower():
                        target_model = model_id
                        break
                
                # Try number
                try:
                    index = int(model_arg) - 1
                    if 0 <= index < len(models):
                        target_model = models[index][0]
                except ValueError:
                    pass
            
            if target_model:
                if self.agent.switch_model(target_model):
                    model_info = UnifiedClaudeAgent.SUPPORTED_MODELS[target_model]
                    model_name = model_info.get("name", target_model)
                    print(f"{self.colors.success(f'Switched to: {model_name}')}")
                else:
                    print(f"{self.colors.error('Failed to switch model')}")
            else:
                print(f"{self.colors.error(f'Model not found: {model_arg}')}")
                self._show_available_models_for_switch()
        
        elif command in ['quit', 'exit', 'q']:
            return False
        
        else:
            print(f"{self.colors.error(f'Unknown command: {command}')}")
            print(f"{self.colors.info('Type /help for available commands')}")
        
        return True
    
    def _show_available_models_for_switch(self):
        """Show models available for switching"""
        print(f"\n{self.colors.dim('Available models:')}")
        models = list(UnifiedClaudeAgent.SUPPORTED_MODELS.items())
        for i, (model_id, info) in enumerate(models, 1):
            name = info["name"]
            is_beta = info.get("beta_header") is not None
            beta_tag = f" {self.colors.bright_yellow('[BETA]')}" if is_beta else ""
            print(f"  {i}. {name}{beta_tag}")
    
    def _show_help(self):
        """Show comprehensive help"""
        help_text = f"""
{self.colors.bright_blue('Available Commands:')}
{self.colors.dim('─' * 60)}

{self.colors.bright_white('Chat Commands:')}
  {self.colors.cyan('/help')}         - Show this help message
  {self.colors.cyan('/history [n]')}  - Show last n messages (default: 10)
  {self.colors.cyan('/search <term>')} - Search conversation history
  {self.colors.cyan('/clear')}        - Clear conversation history

{self.colors.bright_white('Model & Configuration:')}
  {self.colors.cyan('/models')}       - List available models
  {self.colors.cyan('/switch <model>')} - Switch to different model
  {self.colors.cyan('/config')}       - Show current configuration
  {self.colors.cyan('/config edit')}  - Interactive configuration editor
  {self.colors.cyan('/stats')}        - Show conversation statistics

{self.colors.bright_white('File & Export:')}
  {self.colors.cyan('/files')}        - List files available for inclusion
  {self.colors.cyan('/export <format>')} - Export conversation
                    Formats: json, txt, md, html, csv, all
                    Options: no-metadata, no-timestamps, privacy, compress
  {self.colors.cyan('/info [agent]')} - Show agent information

{self.colors.bright_white('System:')}
  {self.colors.cyan('/quit')}         - Exit the application

{self.colors.bright_blue('File Inclusion:')}
{self.colors.dim('─' * 60)}
Use {self.colors.bright_white('{filename}')} in your messages to include file contents.
Example: "Analyze this code: {self.colors.bright_white('{main.py}')}"

{self.colors.bright_blue('Tips:')}
{self.colors.dim('─' * 60)}
• Use Tab for command auto-completion
• Ctrl+C to interrupt (use /quit to exit properly)
• Commands support partial matching
• File paths are searched in common directories
• Export supports multiple formats and privacy filtering
        """
        print(help_text)
    
    def interactive_chat(self):
        """Main interactive chat loop"""
        if not self.agent:
            print(f"{self.colors.error('No agent loaded')}")
            return
        
        model_info = self.agent.get_model_info()
        model_name = model_info.get("name", "Unknown")
        is_beta = model_info.get("beta_header") is not None
        beta_tag = f" {self.colors.bright_yellow('[BETA]')}" if is_beta else ""
        
        print(f"\n{self.colors.bright_green('🚀 Starting interactive chat')}")
        print(f"{self.colors.bright_blue('Agent:')} {self.colors.bright_white(self.agent.agent_id)}")
        print(f"{self.colors.bright_blue('Model:')} {self.colors.bright_white(model_name)}{beta_tag}")
        
        if is_beta:
            print(f"{self.colors.bright_yellow('⚠️  You are using a beta model with experimental features')}")
        
        print(f"{self.colors.dim('Type /help for commands, /quit to exit')}")
        print()
        
        while True:
            try:
                # Get user input
                prompt = f"{self.colors.bright_cyan('You:')} "
                user_input = input(prompt).strip()
                
                if not user_input:
                    continue
                
                # Handle commands
                if user_input.startswith('/'):
                    if not self._handle_command(user_input):
                        break  # Exit command
                    continue
                
                # Send message to agent
                print(f"\n{self.colors.bright_green('Assistant:')} ", end="", flush=True)
                
                response_text = ""
                try:
                    for chunk in self.agent.call_api(user_input):
                        print(chunk, end="", flush=True)
                        response_text += chunk
                    print("\n")
                except Exception as e:
                    print(f"\n{self.colors.error(f'Error: {e}')}")
                
            except KeyboardInterrupt:
                print(f"\n{self.colors.warning('Use /quit to exit properly')}")
            except EOFError:
                break
            except Exception as e:
                print(f"\n{self.colors.error(f'Unexpected error: {e}')}")
        
        # Save command history
        try:
            readline.write_history_file(str(self.history_file))
        except:
            pass
        
        print(f"\n{self.colors.bright_green('Thank you for using Claude Chat Agent!')}")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Unified Claude Chat Agent - Professional AI Chat Interface",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --agent-id my-agent
  %(prog)s --agent-id my-agent --model claude-sonnet-4-beta-1m
  %(prog)s --list
  %(prog)s --agent-id my-agent --export html
  %(prog)s --agent-id my-agent --config
        """
    )
    
    # Required arguments
    parser.add_argument(
        "--agent-id", 
        help="Agent ID for the chat session"
    )
    
    # Optional arguments
    parser.add_argument(
        "--model",
        choices=list(UnifiedClaudeAgent.SUPPORTED_MODELS.keys()),
        help="Claude model to use"
    )
    
    parser.add_argument(
        "--list",
        action="store_true",
        help="List all available agents"
    )
    
    parser.add_argument(
        "--info",
        metavar="AGENT_ID",
        help="Show detailed information for an agent"
    )
    
    parser.add_argument(
        "--export",
        choices=["json", "txt", "md", "html", "csv", "all"],
        help="Export conversation in specified format"
    )
    
    parser.add_argument(
        "--config",
        action="store_true",
        help="Configure agent interactively"
    )
    
    parser.add_argument(
        "--temperature",
        type=float,
        help="Override temperature (0.0-2.0)"
    )
    
    parser.add_argument(
        "--max-tokens",
        type=int,
        help="Override max tokens"
    )
    
    parser.add_argument(
        "--no-stream",
        action="store_true",
        help="Disable streaming responses"
    )
    
    parser.add_argument(
        "--no-color",
        action="store_true",
        help="Disable colored output"
    )
    
    parser.add_argument(
        "--output",
        help="Output directory for exports"
    )
    
    # Parse arguments
    args = parser.parse_args()
    
    # Initialize CLI
    cli = LegendaryCLI()
    
    # Handle color preference
    if args.no_color:
        cli.colors = ColorHelper(disable_color=True)
    
    # Handle list command
    if args.list:
        cli._list_agents()
        return
    
    # Handle info command
    if args.info:
        cli._show_agent_info(args.info)
        return
    
    # Validate agent ID
    if not args.agent_id:
        print(f"{cli.colors.error('Error: --agent-id is required')}")
        print(f"{cli.colors.info('Use --list to see available agents')}")
        parser.print_help()
        sys.exit(1)
    
    # Validate agent ID format
    valid, message = validate_agent_id(args.agent_id)
    if not valid:
        print(f"{cli.colors.error(f'Invalid agent ID: {message}')}")
        sys.exit(1)
    
    try:
        # Determine model
        model = args.model
        if not model:
            # Check if agent exists
            agents = UnifiedClaudeAgent.list_agents()
            existing_agent = next((a for a in agents if a["id"] == args.agent_id), None)
            
            if existing_agent:
                model = existing_agent.get("model", "claude-sonnet-4-20250514")
            else:
                # New agent - show model selection
                print(f"{cli.colors.bright_blue('Creating new agent:')} {args.agent_id}")
                model = cli._show_model_selection()
        
        # Initialize agent
        print(f"{cli.colors.info('Initializing agent...')}")
        
        cli.agent = UnifiedClaudeAgent(args.agent_id, model)
        export_dir = Path(args.output) if args.output else cli.agent.base_dir / "exports"
        cli.exporter = ConversationExporter(export_dir)
        
        # Apply overrides
        overrides = {}
        if args.temperature is not None:
            overrides["temperature"] = args.temperature
        if args.max_tokens is not None:
            overrides["max_tokens"] = args.max_tokens
        if args.no_stream:
            overrides["stream"] = False
        
        if overrides:
            cli.agent.validate_and_update_config(overrides)
            print(f"{cli.colors.success('Configuration overrides applied')}")
        
        # Handle specific commands
        if args.config:
            cli._interactive_config()
            return
        
        if args.export:
            cli._handle_export_command([args.export])
            return
        
        # Start interactive chat
        cli.interactive_chat()
        
    except KeyboardInterrupt:
        print(f"\n{cli.colors.warning('Interrupted by user')}")
    except Exception as e:
        print(f"{cli.colors.error(f'Error: {e}')}")
        sys.exit(1)


if __name__ == "__main__":
    main()