#!/usr/bin/env python3
"""
Unified Anthropic Claude Chat Agent - Production-Ready Chat Interface

This application provides a complete implementation of a chat agent that supports
all available Claude models from Anthropic using their standard completions API.

Features:
- Persistent conversation history with incremental backups
- Streaming and non-streaming response support
- File inclusion in messages via {filename} syntax with programming file support
- Advanced configuration management
- Complete logging and statistics
- Export capabilities (JSON, TXT, MD, HTML)
- Secure API key management
- Interactive CLI with colored output
- Support for all Claude models including beta versions

Supported Models:
- Claude 3.7 Sonnet (standard)
- Claude Sonnet 4 (standard)
- Claude 3.7 Sonnet Beta 128k (enhanced output)
- Claude Sonnet 4 Beta 1M (extended context)

Usage Examples:
    # Start interactive chat
    python main.py --agent-id my-agent --model claude-sonnet-4
    
    # List all agents
    python main.py --list
    
    # Export conversation
    python main.py --agent-id my-agent --export html
    
    # Configure agent settings
    python main.py --agent-id my-agent --config
"""

import os
import sys
import json
import requests
import re
import logging
import shutil
import time
from dataclasses import dataclass, asdict
from typing import Optional, Generator, List, Dict, Any, Tuple
from pathlib import Path
from datetime import datetime
from requests.exceptions import RequestException, Timeout

from config import AgentConfig
from utils import ColorHelper, FileHelper, BackupManager


class UnifiedClaudeAgent:
    """Unified Claude Chat Agent with support for all Claude models and configurations"""

    SUPPORTED_MODELS = {
        "claude-3-7-sonnet-20250219": {
            "name": "Claude 3.7 Sonnet",
            "description": "Claude 3.7 Sonnet model from Anthropic",
            "timeout": 300,
            "max_output_tokens": 128000,
            "beta_header": None,
            "context_window": 200000
        },
        "claude-sonnet-4-20250514": {
            "name": "Claude Sonnet 4",
            "description": "Claude Sonnet 4 model from Anthropic with enhanced capabilities",
            "timeout": 300,
            "max_output_tokens": 64000,
            "beta_header": None,
            "context_window": 200000
        },
        "claude-3-7-sonnet-beta-128k": {
            "name": "Claude 3.7 Sonnet Beta 128k",
            "description": "Claude 3.7 Sonnet with enhanced 128k output capability",
            "timeout": 300,
            "max_output_tokens": 128000,
            "beta_header": "output-128k-2025-02-19",
            "context_window": 200000,
            "base_model": "claude-3-7-sonnet-20250219"
        },
        "claude-sonnet-4-beta-1m": {
            "name": "Claude Sonnet 4 Beta 1M",
            "description": "Claude Sonnet 4 with extended 1 million token context window",
            "timeout": 600,
            "max_output_tokens": 64000,
            "beta_header": "context-1m-2025-08-07",
            "context_window": 1000000,
            "base_model": "claude-sonnet-4-20250514"
        }
    }

    SUPPORTED_EXTENSIONS = {
        # Programming languages
        '.py', '.r', '.js', '.ts', '.jsx', '.tsx', '.java', '.c', '.cpp', '.cc', '.cxx',
        '.h', '.hpp', '.cs', '.php', '.rb', '.go', '.rs', '.swift', '.kt', '.scala',
        '.clj', '.hs', '.ml', '.fs', '.vb', '.pl', '.pm', '.sh', '.bash', '.zsh', '.fish',
        '.ps1', '.bat', '.cmd', '.sql', '.html', '.htm', '.css', '.scss', '.sass', '.less',
        '.xml', '.xsl', '.xslt', '.json', '.yaml', '.yml', '.toml', '.ini', '.cfg', '.conf',
        '.properties', '.env', '.dockerfile', '.docker', '.makefile', '.cmake', '.gradle',
        '.sbt', '.pom', '.lock', '.mod', '.sum',

        # Data and markup
        '.md', '.markdown', '.rst', '.tex', '.latex', '.csv', '.tsv', '.jsonl', '.ndjson',
        '.xml', '.svg', '.rss', '.atom', '.plist',

        # Configuration and infrastructure
        '.tf', '.tfvars', '.hcl', '.nomad', '.consul', '.vault', '.k8s', '.kubectl',
        '.helm', '.kustomize', '.ansible', '.inventory', '.playbook',

        # Documentation and text
        '.txt', '.log', '.out', '.err', '.trace', '.debug', '.info', '.warn', '.error',
        '.readme', '.license', '.changelog', '.authors', '.contributors', '.todo',

        # Notebooks and scripts
        '.ipynb', '.rmd', '.qmd', '.jl', '.m', '.octave', '.R', '.Rmd',

        # Web and API
        '.graphql', '.gql', '.rest', '.http', '.api', '.postman', '.insomnia',

        # Other useful formats
        '.editorconfig', '.gitignore', '.gitattributes', '.dockerignore', '.eslintrc',
        '.prettierrc', '.babelrc', '.webpack', '.rollup', '.vite', '.parcel'
    }

    def __init__(self, agent_id: str, model: str = "claude-sonnet-4-20250514"):
        """
        Initialize the Unified Claude Agent
        
        Args:
            agent_id: Unique identifier for this agent instance
            model: Claude model to use (see SUPPORTED_MODELS for options)
        """
        self.agent_id = agent_id
        self.model = model
        self.base_dir = Path(f"agents/{agent_id}")
        self.api_url = "https://api.anthropic.com/v1/messages"

        # Validate model
        if model not in self.SUPPORTED_MODELS:
            raise ValueError(f"Unsupported model: {model}. Supported models: {list(self.SUPPORTED_MODELS.keys())}")

        # Initialize components
        self.colors = ColorHelper()
        self.file_helper = FileHelper(self.SUPPORTED_EXTENSIONS)
        self.backup_manager = BackupManager(self.base_dir / "backups")

        # Setup directories and logging
        self._setup_directories()
        self._setup_logging()

        # Load configuration and history
        self.config = self._load_config()
        self.messages = self._load_history()

        # Configure API key
        self.api_key = self._get_api_key()

        self.logger.info(f"Initialized Unified Claude Agent: {agent_id} with model: {model}")

    def _setup_directories(self):
        """Create necessary directory structure"""
        directories = [
            self.base_dir,
            self.base_dir / "backups",
            self.base_dir / "logs",
            self.base_dir / "exports",
            self.base_dir / "uploads"
        ]

        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)

    def _setup_logging(self):
        """Configure logging to file and console"""
        log_file = self.base_dir / "logs" / f"{datetime.now().strftime('%Y-%m-%d')}.log"

        self.logger = logging.getLogger(f"UnifiedClaudeAgent_{self.agent_id}")
        self.logger.setLevel(logging.INFO)
        self.logger.handlers.clear()

        # File handler
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(file_formatter)

        # Console handler
        console_handler = logging.StreamHandler()
        console_formatter = logging.Formatter('%(levelname)s: %(message)s')
        console_handler.setFormatter(console_formatter)
        console_handler.setLevel(logging.WARNING)

        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)

    def _load_config(self) -> AgentConfig:
        """Load agent configuration from config.yaml"""
        config_file = self.base_dir / "config.yaml"

        if config_file.exists():
            try:
                import yaml
                with open(config_file, 'r', encoding='utf-8') as f:
                    config_data = yaml.safe_load(f)
                    config = AgentConfig(**config_data)
                    # Override model if specified during initialization
                    if self.model != config.model:
                        config.model = self.model
                    return config
            except Exception as e:
                self.logger.error(f"Error loading config: {e}")
                return AgentConfig(model=self.model)
        else:
            config = AgentConfig(model=self.model)
            self._save_config(config)
            return config

    def _save_config(self, config: Optional[AgentConfig] = None):
        """Save agent configuration to config.yaml"""
        if config is None:
            config = self.config

        config.updated_at = datetime.now().isoformat()
        config_file = self.base_dir / "config.yaml"

        try:
            import yaml
            with open(config_file, 'w', encoding='utf-8') as f:
                yaml.dump(asdict(config), f, default_flow_style=False, allow_unicode=True)
        except Exception as e:
            self.logger.error(f"Error saving config: {e}")

    def _get_api_key(self) -> str:
        """Get API key from environment, secrets file, or user input"""
        # Try environment variable first
        api_key = os.getenv('ANTHROPIC_API_KEY')
        if api_key:
            self.logger.info("Using API key from environment variable")
            return api_key

        # Try secrets file
        secrets_file = self.base_dir / "secrets.json"
        if secrets_file.exists():
            try:
                with open(secrets_file, 'r') as f:
                    secrets = json.load(f)
                    api_key = secrets.get('keys', {}).get('default')
                    if api_key:
                        self.logger.info("Using API key from secrets file")
                        return api_key
            except Exception as e:
                self.logger.error(f"Error reading secrets file: {e}")

        # Request from user
        model_display = self.SUPPORTED_MODELS[self.config.model]["name"]
        print(f"{self.colors.yellow()}API key not found for Anthropic {model_display}.{self.colors.reset()}")
        print("You can set the ANTHROPIC_API_KEY environment variable or enter it now.")

        api_key = input(f"{self.colors.cyan()}Enter API key for Anthropic {model_display}: {self.colors.reset()}").strip()

        if not api_key:
            raise ValueError("API key is required")

        # Save to secrets file
        secrets = {
            "provider": "anthropic",
            "keys": {
                "default": api_key
            }
        }

        try:
            with open(secrets_file, 'w') as f:
                json.dump(secrets, f, indent=2)

            # Add to .gitignore
            self.file_helper.ensure_gitignore_entry('**/secrets.json\nsecrets.json')

            masked_key = f"{api_key[:4]}...{api_key[-2:]}" if len(api_key) > 6 else "***"
            print(f"{self.colors.green()}API key saved ({masked_key}){self.colors.reset()}")
            self.logger.info(f"API key saved for user (length: {len(api_key)})")

        except Exception as e:
            self.logger.error(f"Error saving API key: {e}")
            print(f"{self.colors.red()}Warning: Could not save API key to file{self.colors.reset()}")

        return api_key

    def _load_history(self) -> List[Dict[str, Any]]:
        """Load conversation history from history.json"""
        history_file = self.base_dir / "history.json"

        if history_file.exists():
            try:
                with open(history_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                self.logger.error(f"Error loading history: {e}")
                return []
        return []

    def _save_history(self):
        """Save conversation history with incremental backup"""
        history_file = self.base_dir / "history.json"

        if history_file.exists():
            self.backup_manager.create_backup(history_file, "history")

        try:
            with open(history_file, 'w', encoding='utf-8') as f:
                json.dump(self.messages, f, indent=2, ensure_ascii=False)
        except Exception as e:
            self.logger.error(f"Error saving history: {e}")

    def add_message(self, role: str, content: str, metadata: Optional[Dict[str, Any]] = None):
        """Add message to conversation history"""
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat(),
            "metadata": metadata or {}
        }

        self.messages.append(message)

        # Truncate history if needed
        if len(self.messages) > self.config.max_history_size:
            removed = self.messages[:-self.config.max_history_size]
            self.messages = self.messages[-self.config.max_history_size:]
            self.logger.info(f"Truncated history: removed {len(removed)} old messages")

        self._save_history()

    def _build_api_payload(self, new_message: str, override_config: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Build API request payload"""
        processed_message = self.file_helper.process_file_inclusions(
            new_message, 
            self.base_dir / 'uploads',
            self.logger
        )

        messages = []
        
        # Add conversation history (excluding system messages for Anthropic API)
        for msg in self.messages:
            if msg["role"] in ["user", "assistant"]:
                messages.append({
                    "role": msg["role"],
                    "content": msg["content"]
                })

        # Add new message
        messages.append({
            "role": "user",
            "content": processed_message
        })

        config = asdict(self.config)
        if override_config:
            config.update(override_config)

        # Ensure max_tokens doesn't exceed model limit
        max_tokens = config["max_tokens"]
        model_info = self.SUPPORTED_MODELS.get(config["model"], {})
        max_output_tokens = model_info.get("max_output_tokens", 4096)
        
        if max_tokens and max_tokens > max_output_tokens:
            max_tokens = max_output_tokens
            self.logger.info(f"Adjusted max_tokens from {config['max_tokens']} to {max_tokens} (model limit)")

        # Determine actual model name for API call
        actual_model = config["model"]
        if "beta" in actual_model.lower():
            # For beta models, use the base model name in the API call
            base_model = model_info.get("base_model")
            if base_model:
                actual_model = base_model

        payload = {
            "model": actual_model,
            "max_tokens": max_tokens or max_output_tokens,
            "temperature": config["temperature"],
            "messages": messages
        }

        # Add system prompt if available
        if self.config.system_prompt and self.config.system_prompt.strip():
            payload["system"] = self.config.system_prompt.strip()

        # Add streaming if enabled
        if config["stream"]:
            payload["stream"] = True

        # Add top_p if different from default
        if config.get("top_p") and config["top_p"] != 1.0:
            payload["top_p"] = config["top_p"]

        return payload

    def _get_request_headers(self) -> Dict[str, str]:
        """Get request headers including beta headers if needed"""
        headers = {
            "Content-Type": "application/json",
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01"
        }

        # Add beta header if model requires it
        model_info = self.SUPPORTED_MODELS.get(self.config.model, {})
        beta_header = model_info.get("beta_header")
        if beta_header:
            headers["anthropic-beta"] = beta_header
            self.logger.info(f"Using beta header: {beta_header}")

        return headers

    def _make_api_request(self, payload: Dict[str, Any]) -> requests.Response:
        """Make API request with retries and error handling"""
        headers = self._get_request_headers()
        timeout = self.SUPPORTED_MODELS[self.config.model]["timeout"]
        
        self.logger.info(f"Using timeout of {timeout}s for {self.SUPPORTED_MODELS[self.config.model]['name']}")

        max_retries = 3
        base_delay = 1

        for attempt in range(max_retries):
            try:
                self.logger.info(f"Making API request (attempt {attempt + 1}/{max_retries}) with {timeout}s timeout...")

                response = requests.post(
                    self.api_url,
                    headers=headers,
                    json=payload,
                    stream=payload.get("stream", True),
                    timeout=timeout
                )

                if response.status_code == 200:
                    self.logger.info("API request successful")
                    return response
                elif response.status_code == 401:
                    raise ValueError("Invalid API key")
                elif response.status_code == 403:
                    raise ValueError("API access forbidden")
                elif response.status_code == 429:
                    delay = base_delay * (2 ** attempt)
                    self.logger.warning(f"Rate limited, retrying in {delay}s...")
                    time.sleep(delay)
                    continue
                elif response.status_code >= 500:
                    delay = base_delay * (2 ** attempt)
                    self.logger.warning(f"Server error {response.status_code}, retrying in {delay}s...")
                    time.sleep(delay)
                    continue
                else:
                    try:
                        error_content = response.text[:500] if response.text else "No response text"
                        self.logger.error(f"API request failed with status {response.status_code}: {error_content}")
                    except:
                        self.logger.error(f"API request failed with status {response.status_code}")
                    response.raise_for_status()

            except Timeout:
                self.logger.warning(f"Request timed out after {timeout}s (attempt {attempt + 1}/{max_retries})")
                if attempt == max_retries - 1:
                    raise Exception(f"Request timed out after {timeout}s.")
                delay = base_delay * (2 ** attempt)
                self.logger.warning(f"Retrying in {delay}s...")
                time.sleep(delay)
            except RequestException as e:
                self.logger.warning(f"Request exception: {e}")
                if attempt == max_retries - 1:
                    raise
                delay = base_delay * (2 ** attempt)
                self.logger.warning(f"Request failed ({e}), retrying in {delay}s...")
                time.sleep(delay)

        raise Exception(f"Failed to complete API request after {max_retries} attempts")

    def _parse_streaming_response(self, response: requests.Response) -> Generator[str, None, None]:
        """Parse streaming response from Anthropic API"""
        accumulated_text = ""
        try:
            for line in response.iter_lines():
                if not line:
                    continue
                line = line.decode('utf-8').strip()
                
                if not line:
                    continue
                    
                # Parse Server-Sent Events format
                if line.startswith('data: '):
                    data_str = line[6:]  # Remove 'data: ' prefix
                    if data_str == '[DONE]':
                        break
                        
                    try:
                        event = json.loads(data_str)
                        
                        if event.get("type") == "content_block_delta":
                            delta_text = event.get("delta", {}).get("text", "")
                            if delta_text:
                                accumulated_text += delta_text
                                yield delta_text
                        elif event.get("type") == "message_stop":
                            break
                            
                    except json.JSONDecodeError as e:
                        self.logger.warning(f"Invalid JSON in stream: {data_str} - {e}")
                        continue
                        
        except Exception as e:
            self.logger.error(f"Error parsing streaming response: {e}")

        # Save complete assistant message
        if accumulated_text.strip():
            self.add_message("assistant", accumulated_text)

    def _parse_non_streaming_response(self, response: requests.Response) -> str:
        """Parse non-streaming response from Anthropic API"""
        try:
            data = response.json()
            
            content_blocks = data.get("content", [])
            if content_blocks and len(content_blocks) > 0:
                text_content = content_blocks[0].get("text", "")
                if text_content:
                    self.add_message("assistant", text_content)
                    return text_content
            
            message = data.get("message", "")
            if message:
                self.add_message("assistant", message)
                return message
                
            return "No response content received"
            
        except Exception as e:
            self.logger.error(f"Error parsing non-streaming response: {e}")
            try:
                response_text = response.text[:500] if response.text else "No response text"
                self.logger.error(f"Response content: {response_text}")
            except:
                pass
            return f"Error parsing response: {e}"

    def call_api(self, new_message: str, override_config: Optional[Dict[str, Any]] = None) -> Generator[str, None, None]:
        """Call Claude API with new message"""
        try:
            self.add_message("user", new_message)
            payload = self._build_api_payload(new_message, override_config)
            self.logger.info(f"Making API call to {self.api_url}")
            
            # Log payload structure (hide sensitive data)
            debug_payload = payload.copy()
            if 'messages' in debug_payload:
                debug_payload['messages'] = f"[{len(debug_payload['messages'])} messages]"
            self.logger.info(f"Payload structure: {json.dumps(debug_payload, indent=2)}")

            model_display = self.SUPPORTED_MODELS[self.config.model]['name']
            timeout = self.SUPPORTED_MODELS[self.config.model]["timeout"]

            print(f"{self.colors.yellow()}🤖 Using {model_display} (timeout: {timeout//60}m {timeout%60}s)...{self.colors.reset()}")

            response = self._make_api_request(payload)

            if payload.get("stream", True):
                yield from self._parse_streaming_response(response)
            else:
                result = self._parse_non_streaming_response(response)
                yield result

        except Exception as e:
            error_msg = f"API call failed: {e}"
            self.logger.error(error_msg)
            yield error_msg

    def clear_history(self):
        """Clear conversation history with backup"""
        if self.messages:
            self.backup_manager.create_backup(
                self.base_dir / "history.json", 
                "history_cleared"
            )
        
        self.messages.clear()
        self._save_history()
        self.logger.info("Conversation history cleared")

    def get_statistics(self) -> Dict[str, Any]:
        """Get conversation statistics"""
        if not self.messages:
            return {
                "total_messages": 0,
                "user_messages": 0,
                "assistant_messages": 0,
                "total_characters": 0,
                "average_message_length": 0,
                "first_message": None,
                "last_message": None,
                "conversation_duration": None,
                "model_info": self.SUPPORTED_MODELS[self.config.model]
            }

        user_msgs = [m for m in self.messages if m["role"] == "user"]
        assistant_msgs = [m for m in self.messages if m["role"] == "assistant"]

        total_chars = sum(len(m["content"]) for m in self.messages)
        avg_length = total_chars // len(self.messages) if self.messages else 0

        first_time = datetime.fromisoformat(self.messages[0]["timestamp"])
        last_time = datetime.fromisoformat(self.messages[-1]["timestamp"])
        duration = last_time - first_time

        return {
            "total_messages": len(self.messages),
            "user_messages": len(user_msgs),
            "assistant_messages": len(assistant_msgs),
            "total_characters": total_chars,
            "average_message_length": avg_length,
            "first_message": first_time.strftime("%Y-%m-%d %H:%M:%S"),
            "last_message": last_time.strftime("%Y-%m-%d %H:%M:%S"),
            "conversation_duration": str(duration).split('.')[0] if duration.total_seconds() > 0 else "0:00:00",
            "model_info": self.SUPPORTED_MODELS[self.config.model]
        }

    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the current model"""
        return self.SUPPORTED_MODELS.get(self.config.model, {})

    def switch_model(self, new_model: str) -> bool:
        """Switch to a different Claude model"""
        if new_model not in self.SUPPORTED_MODELS:
            self.logger.error(f"Unsupported model: {new_model}")
            return False
            
        old_model = self.config.model
        self.config.model = new_model
        self.model = new_model
        self._save_config()
        
        self.logger.info(f"Switched model from {old_model} to {new_model}")
        return True

    def list_available_models(self) -> List[Tuple[str, str, bool]]:
        """List all available models with their info"""
        models = []
        for model_id, info in self.SUPPORTED_MODELS.items():
            is_beta = info.get("beta_header") is not None
            models.append((model_id, info["name"], is_beta))
        return models

    def search_history(self, term: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Search conversation history for a term"""
        results = []
        term_lower = term.lower()

        for i, msg in enumerate(self.messages):
            if term_lower in msg["content"].lower():
                results.append({
                    "index": i,
                    "message": msg,
                    "preview": msg["content"][:100] + "..." if len(msg["content"]) > 100 else msg["content"]
                })

            if len(results) >= limit:
                break

        return results

    def validate_and_update_config(self, override_config: Optional[Dict[str, Any]] = None):
        """Validate and update configuration"""
        if override_config:
            for key, value in override_config.items():
                if hasattr(self.config, key):
                    setattr(self.config, key, value)
                else:
                    self.logger.warning(f"Unknown configuration key: {key}")
            self.config.updated_at = datetime.now().isoformat()
            self._save_config()

    @staticmethod
    def list_agents() -> List[Dict[str, Any]]:
        """List all available agents"""
        agents_dir = Path("agents")
        agents = []

        if not agents_dir.exists():
            return agents

        for agent_dir in agents_dir.iterdir():
            if agent_dir.is_dir():
                config_file = agent_dir / "config.yaml"
                history_file = agent_dir / "history.json"

                agent_info = {
                    "id": agent_dir.name,
                    "path": str(agent_dir),
                    "exists": True
                }

                if config_file.exists():
                    try:
                        import yaml
                        with open(config_file) as f:
                            config = yaml.safe_load(f)
                            agent_info["model"] = config.get("model", "claude-sonnet-4-20250514")
                            agent_info["created_at"] = config.get("created_at")
                            agent_info["updated_at"] = config.get("updated_at")
                    except:
                        pass

                if history_file.exists():
                    try:
                        with open(history_file) as f:
                            history = json.load(f)
                            agent_info["message_count"] = len(history)
                            agent_info["history_size"] = history_file.stat().st_size
                    except:
                        agent_info["message_count"] = 0
                        agent_info["history_size"] = 0
                else:
                    agent_info["message_count"] = 0
                    agent_info["history_size"] = 0

                agents.append(agent_info)

        return sorted(agents, key=lambda x: x.get("updated_at", ""))