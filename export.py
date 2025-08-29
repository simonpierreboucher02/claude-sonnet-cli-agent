#!/usr/bin/env python3
"""
Export Module for Unified Claude Agent

This module provides comprehensive export functionality for conversation data,
supporting multiple formats and customization options.

Features:
- Multiple export formats: JSON, TXT, Markdown, HTML, CSV
- Customizable templates and styling
- Metadata inclusion and filtering
- Batch export capabilities
- Export compression and archiving
- Privacy-aware exports with sensitive data filtering
"""

import os
import json
import html
import csv
import zipfile
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional, Set
from dataclasses import dataclass, asdict
import tempfile


@dataclass
class ExportOptions:
    """Configuration options for exports"""
    include_metadata: bool = True
    include_timestamps: bool = True
    include_statistics: bool = True
    filter_roles: Optional[Set[str]] = None  # If set, only export these roles
    max_message_length: Optional[int] = None  # Truncate messages if longer
    date_range: Optional[tuple] = None  # (start_date, end_date) as ISO strings
    compress_output: bool = False
    template_name: str = "default"
    custom_css: Optional[str] = None
    privacy_mode: bool = False  # Filter out potentially sensitive data


class ConversationExporter:
    """Main class for exporting conversation data"""
    
    def __init__(self, export_dir: Path):
        """
        Initialize exporter
        
        Args:
            export_dir: Directory where exports will be saved
        """
        self.export_dir = Path(export_dir)
        self.export_dir.mkdir(parents=True, exist_ok=True)
        
        # Default templates directory
        self.templates_dir = self.export_dir / "templates"
        self.templates_dir.mkdir(exist_ok=True)
        
        self._create_default_templates()
    
    def _create_default_templates(self):
        """Create default export templates"""
        # HTML template
        html_template = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{title}}</title>
    <style>
        :root {
            --primary-color: #2563eb;
            --secondary-color: #f1f5f9;
            --text-color: #1e293b;
            --border-color: #e2e8f0;
            --user-bg: #3b82f6;
            --assistant-bg: #10b981;
            --code-bg: #f8fafc;
            --success-color: #059669;
            --warning-color: #d97706;
            --error-color: #dc2626;
        }

        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen', 'Ubuntu', 'Cantarell', sans-serif;
            line-height: 1.6;
            color: var(--text-color);
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 2rem;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 1rem;
            box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.25);
            overflow: hidden;
        }

        .header {
            background: var(--primary-color);
            color: white;
            padding: 2rem;
            text-align: center;
        }

        .header h1 {
            font-size: 2.5rem;
            margin-bottom: 0.5rem;
            font-weight: 700;
        }

        .header-info {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 1rem;
            margin-top: 2rem;
            font-size: 0.95rem;
        }

        .stats {
            background: var(--secondary-color);
            padding: 2rem;
            border-bottom: 1px solid var(--border-color);
        }

        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 1rem;
        }

        .stat-item {
            text-align: center;
            padding: 1.5rem;
            background: white;
            border-radius: 0.75rem;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
            border: 1px solid var(--border-color);
        }

        .stat-value {
            font-size: 2rem;
            font-weight: bold;
            color: var(--primary-color);
            margin-bottom: 0.25rem;
        }

        .stat-label {
            font-size: 0.875rem;
            color: #64748b;
            font-weight: 500;
        }

        .messages {
            padding: 2rem;
            max-height: 70vh;
            overflow-y: auto;
        }

        .message {
            margin-bottom: 2rem;
            display: flex;
            align-items: flex-start;
            gap: 1rem;
        }

        .message.user {
            flex-direction: row-reverse;
        }

        .message-avatar {
            width: 3rem;
            height: 3rem;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.25rem;
            font-weight: bold;
            color: white;
            flex-shrink: 0;
        }

        .message.user .message-avatar {
            background: var(--user-bg);
        }

        .message.assistant .message-avatar {
            background: var(--assistant-bg);
        }

        .message-content {
            flex: 1;
            background: white;
            border: 1px solid var(--border-color);
            border-radius: 1rem;
            padding: 1.5rem;
            box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
            position: relative;
        }

        .message.user .message-content {
            background: #eff6ff;
            border-color: var(--user-bg);
        }

        .message.assistant .message-content {
            background: #f0fdf4;
            border-color: var(--assistant-bg);
        }

        .message-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 1rem;
            padding-bottom: 0.5rem;
            border-bottom: 1px solid var(--border-color);
        }

        .message-role {
            font-weight: 600;
            text-transform: capitalize;
            font-size: 1rem;
        }

        .message-time {
            font-size: 0.8rem;
            color: #64748b;
            font-family: 'Monaco', 'Menlo', monospace;
        }

        .message-text {
            white-space: pre-wrap;
            word-wrap: break-word;
            line-height: 1.7;
        }

        .code-block {
            background: var(--code-bg);
            border: 1px solid var(--border-color);
            border-radius: 0.5rem;
            padding: 1rem;
            margin: 1rem 0;
            overflow-x: auto;
            font-family: 'Monaco', 'Menlo', 'Consolas', monospace;
            font-size: 0.9rem;
        }

        .footer {
            background: var(--secondary-color);
            padding: 1.5rem 2rem;
            text-align: center;
            font-size: 0.875rem;
            color: #64748b;
            border-top: 1px solid var(--border-color);
        }

        .metadata-section {
            margin-top: 2rem;
            padding: 1.5rem;
            background: #f8fafc;
            border-radius: 0.5rem;
            border: 1px solid var(--border-color);
        }

        .metadata-title {
            font-size: 1.1rem;
            font-weight: 600;
            margin-bottom: 1rem;
            color: var(--text-color);
        }

        .metadata-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 0.75rem;
            font-size: 0.9rem;
        }

        .metadata-item {
            display: flex;
            justify-content: space-between;
            padding: 0.5rem 0;
        }

        .metadata-label {
            font-weight: 500;
            color: #374151;
        }

        .metadata-value {
            color: #6b7280;
            font-family: 'Monaco', 'Menlo', monospace;
        }

        @media (max-width: 768px) {
            body {
                padding: 1rem;
            }

            .header {
                padding: 1.5rem;
            }

            .header h1 {
                font-size: 1.875rem;
            }

            .header-info {
                grid-template-columns: 1fr;
            }

            .messages {
                padding: 1rem;
            }

            .message-content {
                padding: 1rem;
            }
        }

        {{custom_css}}
    </style>
</head>
<body>
    <div class="container">
        {{content}}
    </div>
</body>
</html>"""
        
        template_file = self.templates_dir / "default.html"
        with open(template_file, 'w', encoding='utf-8') as f:
            f.write(html_template)
    
    def _apply_filters(self, messages: List[Dict[str, Any]], options: ExportOptions) -> List[Dict[str, Any]]:
        """Apply filters to messages based on export options"""
        filtered_messages = messages.copy()
        
        # Filter by roles
        if options.filter_roles:
            filtered_messages = [
                msg for msg in filtered_messages 
                if msg.get("role") in options.filter_roles
            ]
        
        # Filter by date range
        if options.date_range:
            start_date, end_date = options.date_range
            filtered_messages = [
                msg for msg in filtered_messages 
                if start_date <= msg.get("timestamp", "") <= end_date
            ]
        
        # Truncate messages if needed
        if options.max_message_length:
            for msg in filtered_messages:
                content = msg.get("content", "")
                if len(content) > options.max_message_length:
                    msg["content"] = content[:options.max_message_length] + "..."
        
        # Privacy mode filtering
        if options.privacy_mode:
            filtered_messages = self._apply_privacy_filter(filtered_messages)
        
        return filtered_messages
    
    def _apply_privacy_filter(self, messages: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Apply privacy filtering to remove sensitive data"""
        import re
        
        # Patterns for potentially sensitive data
        patterns = [
            (r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '[EMAIL]'),  # Email addresses
            (r'\b\d{3}-?\d{3}-?\d{4}\b', '[PHONE]'),  # Phone numbers
            (r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b', '[CARD]'),  # Credit card numbers
            (r'\b\d{3}-?\d{2}-?\d{4}\b', '[SSN]'),  # SSN
            (r'(?i)\b(?:api[_-]?key|token|password|secret|credential)[:\s=]+[A-Za-z0-9+/=]{8,}\b', '[API_KEY]'),  # API keys
            (r'\b(?:\d{1,3}\.){3}\d{1,3}\b', '[IP_ADDRESS]'),  # IP addresses
        ]
        
        filtered_messages = []
        for msg in messages:
            filtered_msg = msg.copy()
            content = filtered_msg.get("content", "")
            
            for pattern, replacement in patterns:
                content = re.sub(pattern, replacement, content)
            
            filtered_msg["content"] = content
            filtered_messages.append(filtered_msg)
        
        return filtered_messages
    
    def export_json(self, 
                   agent_id: str, 
                   config: Dict[str, Any], 
                   messages: List[Dict[str, Any]], 
                   statistics: Dict[str, Any],
                   options: ExportOptions = None) -> str:
        """Export conversation to JSON format"""
        if options is None:
            options = ExportOptions()
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"conversation_{agent_id}_{timestamp}.json"
        filepath = self.export_dir / filename
        
        filtered_messages = self._apply_filters(messages, options)
        
        export_data = {
            "agent_id": agent_id,
            "exported_at": datetime.now().isoformat(),
            "export_options": asdict(options),
            "messages": filtered_messages
        }
        
        if options.include_metadata:
            export_data["config"] = config
            export_data["statistics"] = statistics
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)
        
        return str(filepath)
    
    def export_txt(self, 
                   agent_id: str, 
                   config: Dict[str, Any], 
                   messages: List[Dict[str, Any]], 
                   statistics: Dict[str, Any],
                   options: ExportOptions = None) -> str:
        """Export conversation to plain text format"""
        if options is None:
            options = ExportOptions()
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"conversation_{agent_id}_{timestamp}.txt"
        filepath = self.export_dir / filename
        
        filtered_messages = self._apply_filters(messages, options)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            # Header
            f.write("=" * 60 + "\n")
            f.write("CLAUDE CHAT AGENT CONVERSATION EXPORT\n")
            f.write("=" * 60 + "\n\n")
            
            f.write(f"Agent ID: {agent_id}\n")
            f.write(f"Exported: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            
            if options.include_metadata and config:
                model_name = config.get('model', 'Unknown')
                f.write(f"Model: {model_name}\n")
                f.write(f"Temperature: {config.get('temperature', 'N/A')}\n")
            
            f.write("\n" + "=" * 60 + "\n\n")
            
            # Statistics
            if options.include_statistics and statistics:
                f.write("CONVERSATION STATISTICS:\n")
                f.write("-" * 30 + "\n")
                f.write(f"Total Messages: {statistics.get('total_messages', 0)}\n")
                f.write(f"User Messages: {statistics.get('user_messages', 0)}\n")
                f.write(f"Assistant Messages: {statistics.get('assistant_messages', 0)}\n")
                f.write(f"Total Characters: {statistics.get('total_characters', 0):,}\n")
                f.write(f"Average Message Length: {statistics.get('average_message_length', 0):,}\n")
                
                if statistics.get('first_message'):
                    f.write(f"First Message: {statistics['first_message']}\n")
                    f.write(f"Last Message: {statistics['last_message']}\n")
                    f.write(f"Duration: {statistics.get('conversation_duration', 'N/A')}\n")
                
                f.write("\n" + "=" * 60 + "\n\n")
            
            # Messages
            f.write("CONVERSATION:\n")
            f.write("-" * 30 + "\n\n")
            
            for msg in filtered_messages:
                if options.include_timestamps and msg.get("timestamp"):
                    timestamp_str = datetime.fromisoformat(msg["timestamp"]).strftime("%Y-%m-%d %H:%M:%S")
                    f.write(f"[{timestamp_str}] {msg['role'].upper()}:\n")
                else:
                    f.write(f"{msg['role'].upper()}:\n")
                
                f.write("-" * 20 + "\n")
                f.write(f"{msg['content']}\n\n")
        
        return str(filepath)
    
    def export_markdown(self, 
                       agent_id: str, 
                       config: Dict[str, Any], 
                       messages: List[Dict[str, Any]], 
                       statistics: Dict[str, Any],
                       options: ExportOptions = None) -> str:
        """Export conversation to Markdown format"""
        if options is None:
            options = ExportOptions()
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"conversation_{agent_id}_{timestamp}.md"
        filepath = self.export_dir / filename
        
        filtered_messages = self._apply_filters(messages, options)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            # Header
            f.write(f"# Claude Chat Agent Conversation\n\n")
            f.write(f"**Agent ID:** {agent_id}  \n")
            f.write(f"**Exported:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  \n")
            
            if options.include_metadata and config:
                model_name = config.get('model', 'Unknown')
                f.write(f"**Model:** {model_name}  \n")
                f.write(f"**Temperature:** {config.get('temperature', 'N/A')}  \n")
            
            f.write("\n---\n\n")
            
            # Statistics
            if options.include_statistics and statistics:
                f.write("## Conversation Statistics\n\n")
                f.write("| Metric | Value |\n")
                f.write("|--------|-------|\n")
                f.write(f"| Total Messages | {statistics.get('total_messages', 0)} |\n")
                f.write(f"| User Messages | {statistics.get('user_messages', 0)} |\n")
                f.write(f"| Assistant Messages | {statistics.get('assistant_messages', 0)} |\n")
                f.write(f"| Total Characters | {statistics.get('total_characters', 0):,} |\n")
                f.write(f"| Average Message Length | {statistics.get('average_message_length', 0):,} |\n")
                
                if statistics.get('first_message'):
                    f.write(f"| First Message | {statistics['first_message']} |\n")
                    f.write(f"| Last Message | {statistics['last_message']} |\n")
                    f.write(f"| Duration | {statistics.get('conversation_duration', 'N/A')} |\n")
                
                f.write("\n---\n\n")
            
            # Messages
            f.write("## Conversation\n\n")
            
            for msg in filtered_messages:
                role_emoji = "🧑" if msg["role"] == "user" else "🤖"
                
                if options.include_timestamps and msg.get("timestamp"):
                    timestamp_str = datetime.fromisoformat(msg["timestamp"]).strftime("%Y-%m-%d %H:%M:%S")
                    f.write(f"### {role_emoji} {msg['role'].title()} - {timestamp_str}\n\n")
                else:
                    f.write(f"### {role_emoji} {msg['role'].title()}\n\n")
                
                f.write(f"{msg['content']}\n\n")
        
        return str(filepath)
    
    def export_html(self, 
                   agent_id: str, 
                   config: Dict[str, Any], 
                   messages: List[Dict[str, Any]], 
                   statistics: Dict[str, Any],
                   options: ExportOptions = None) -> str:
        """Export conversation to HTML format"""
        if options is None:
            options = ExportOptions()
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"conversation_{agent_id}_{timestamp}.html"
        filepath = self.export_dir / filename
        
        filtered_messages = self._apply_filters(messages, options)
        
        # Load template
        template_file = self.templates_dir / f"{options.template_name}.html"
        if not template_file.exists():
            template_file = self.templates_dir / "default.html"
        
        with open(template_file, 'r', encoding='utf-8') as f:
            template = f.read()
        
        # Build content
        model_name = config.get('model', 'Unknown') if config else 'Unknown'
        title = f"Claude Chat - {agent_id}"
        
        # Header section
        content = f"""
        <div class="header">
            <h1>🤖 Claude Chat Agent</h1>
            <p>Conversation Export</p>
            <div class="header-info">
                <div><strong>Agent ID:</strong> {agent_id}</div>
                <div><strong>Model:</strong> {model_name}</div>
                <div><strong>Exported:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</div>"""
        
        if options.include_metadata and config:
            content += f"""
                <div><strong>Temperature:</strong> {config.get('temperature', 'N/A')}</div>
                <div><strong>Max Tokens:</strong> {config.get('max_tokens', 'N/A')}</div>"""
        
        content += """
            </div>
        </div>"""
        
        # Statistics section
        if options.include_statistics and statistics:
            content += f"""
        <div class="stats">
            <div class="stats-grid">
                <div class="stat-item">
                    <div class="stat-value">{statistics.get('total_messages', 0)}</div>
                    <div class="stat-label">Total Messages</div>
                </div>
                <div class="stat-item">
                    <div class="stat-value">{statistics.get('user_messages', 0)}</div>
                    <div class="stat-label">User Messages</div>
                </div>
                <div class="stat-item">
                    <div class="stat-value">{statistics.get('assistant_messages', 0)}</div>
                    <div class="stat-label">Assistant Messages</div>
                </div>
                <div class="stat-item">
                    <div class="stat-value">{statistics.get('total_characters', 0):,}</div>
                    <div class="stat-label">Total Characters</div>
                </div>
                <div class="stat-item">
                    <div class="stat-value">{statistics.get('average_message_length', 0):,}</div>
                    <div class="stat-label">Avg Message Length</div>
                </div>
                <div class="stat-item">
                    <div class="stat-value">{statistics.get('conversation_duration', 'N/A')}</div>
                    <div class="stat-label">Duration</div>
                </div>
            </div>
        </div>"""
        
        # Messages section
        content += '<div class="messages">'
        
        for msg in filtered_messages:
            role = msg["role"]
            message_content = html.escape(msg["content"])
            
            # Handle code blocks
            if '```' in message_content:
                parts = message_content.split('```')
                formatted_content = ""
                for i, part in enumerate(parts):
                    if i % 2 == 1:  # Code block
                        formatted_content += f'<div class="code-block">{part}</div>'
                    else:
                        formatted_content += part
                message_content = formatted_content
            
            avatar_text = "U" if role == "user" else "AI"
            timestamp_str = ""
            
            if options.include_timestamps and msg.get("timestamp"):
                timestamp_str = datetime.fromisoformat(msg["timestamp"]).strftime("%Y-%m-%d %H:%M:%S")
            
            content += f"""
        <div class="message {role}">
            <div class="message-avatar">{avatar_text}</div>
            <div class="message-content">
                <div class="message-header">
                    <span class="message-role">{role.title()}</span>"""
            
            if timestamp_str:
                content += f'<span class="message-time">{timestamp_str}</span>'
            
            content += f"""
                </div>
                <div class="message-text">{message_content}</div>
            </div>
        </div>"""
        
        content += '</div>'  # Close messages
        
        # Metadata section
        if options.include_metadata and config:
            content += f"""
        <div class="metadata-section">
            <div class="metadata-title">Configuration Details</div>
            <div class="metadata-grid">"""
            
            for key, value in config.items():
                if key not in ['created_at', 'updated_at', 'system_prompt']:
                    content += f"""
                <div class="metadata-item">
                    <span class="metadata-label">{key.replace('_', ' ').title()}:</span>
                    <span class="metadata-value">{value}</span>
                </div>"""
            
            content += """
            </div>
        </div>"""
        
        # Footer
        content += f"""
        <div class="footer">
            Generated by Claude Chat Agent • Agent ID: {agent_id} • {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        </div>"""
        
        # Apply template
        custom_css = options.custom_css or ""
        html_content = template.replace('{{title}}', title)
        html_content = html_content.replace('{{content}}', content)
        html_content = html_content.replace('{{custom_css}}', custom_css)
        
        # Write file
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        if options.compress_output:
            return self._compress_file(filepath)
        
        return str(filepath)
    
    def export_csv(self, 
                   agent_id: str, 
                   config: Dict[str, Any], 
                   messages: List[Dict[str, Any]], 
                   statistics: Dict[str, Any],
                   options: ExportOptions = None) -> str:
        """Export conversation to CSV format"""
        if options is None:
            options = ExportOptions()
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"conversation_{agent_id}_{timestamp}.csv"
        filepath = self.export_dir / filename
        
        filtered_messages = self._apply_filters(messages, options)
        
        # Define CSV headers
        fieldnames = ['role', 'content']
        if options.include_timestamps:
            fieldnames.append('timestamp')
        if options.include_metadata:
            fieldnames.extend(['character_count', 'word_count'])
        
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            
            for msg in filtered_messages:
                row = {
                    'role': msg['role'],
                    'content': msg['content']
                }
                
                if options.include_timestamps and msg.get('timestamp'):
                    row['timestamp'] = msg['timestamp']
                
                if options.include_metadata:
                    content = msg['content']
                    row['character_count'] = len(content)
                    row['word_count'] = len(content.split())
                
                writer.writerow(row)
        
        return str(filepath)
    
    def _compress_file(self, filepath: str) -> str:
        """Compress exported file"""
        file_path = Path(filepath)
        zip_path = file_path.with_suffix(file_path.suffix + '.zip')
        
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            zipf.write(file_path, file_path.name)
        
        # Remove original file
        file_path.unlink()
        
        return str(zip_path)
    
    def batch_export(self, 
                    agent_id: str, 
                    config: Dict[str, Any], 
                    messages: List[Dict[str, Any]], 
                    statistics: Dict[str, Any],
                    formats: List[str],
                    options: ExportOptions = None) -> Dict[str, str]:
        """Export conversation in multiple formats"""
        results = {}
        
        for format_type in formats:
            try:
                if format_type == 'json':
                    results[format_type] = self.export_json(agent_id, config, messages, statistics, options)
                elif format_type == 'txt':
                    results[format_type] = self.export_txt(agent_id, config, messages, statistics, options)
                elif format_type == 'md' or format_type == 'markdown':
                    results[format_type] = self.export_markdown(agent_id, config, messages, statistics, options)
                elif format_type == 'html':
                    results[format_type] = self.export_html(agent_id, config, messages, statistics, options)
                elif format_type == 'csv':
                    results[format_type] = self.export_csv(agent_id, config, messages, statistics, options)
                else:
                    print(f"Warning: Unsupported format '{format_type}' skipped")
            except Exception as e:
                print(f"Error exporting to {format_type}: {e}")
                results[format_type] = f"ERROR: {e}"
        
        return results
    
    def create_archive(self, 
                      agent_id: str, 
                      export_files: List[str], 
                      include_config: bool = True,
                      include_logs: bool = False) -> str:
        """Create a compressed archive of all export files"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        archive_name = f"claude_export_{agent_id}_{timestamp}.zip"
        archive_path = self.export_dir / archive_name
        
        with zipfile.ZipFile(archive_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            # Add export files
            for file_path in export_files:
                if os.path.exists(file_path):
                    zipf.write(file_path, os.path.basename(file_path))
            
            # Add config if requested
            if include_config:
                agent_dir = Path(f"agents/{agent_id}")
                config_file = agent_dir / "config.yaml"
                if config_file.exists():
                    zipf.write(config_file, f"{agent_id}_config.yaml")
            
            # Add logs if requested
            if include_logs:
                agent_dir = Path(f"agents/{agent_id}")
                logs_dir = agent_dir / "logs"
                if logs_dir.exists():
                    for log_file in logs_dir.glob("*.log"):
                        zipf.write(log_file, f"logs/{log_file.name}")
        
        return str(archive_path)