#!/usr/bin/env python3
"""
Configuration Management for Unified Claude Agent

This module provides centralized configuration management for the Claude chat agent,
including model-specific settings, user preferences, and system parameters.

Features:
- Dataclass-based configuration with validation
- Model-specific parameter limits and defaults
- Environment variable support
- YAML configuration file handling
- Configuration migration and versioning
- Validation and error handling
"""

import os
from dataclasses import dataclass, field, asdict
from typing import Optional, Dict, Any, List
from datetime import datetime


@dataclass
class AgentConfig:
    """Configuration parameters for the Claude chat agent"""
    
    # Model configuration
    model: str = "claude-sonnet-4-20250514"
    temperature: float = 1.0
    max_tokens: Optional[int] = None  # Will be set based on model if None
    max_history_size: int = 1000
    stream: bool = True
    system_prompt: Optional[str] = "You are a helpful AI assistant."
    top_p: float = 1.0
    
    # Response format (for compatibility, not used by Anthropic API)
    response_format: str = "text"
    frequency_penalty: float = 0.0
    presence_penalty: float = 0.0
    
    # Interface preferences
    color_output: bool = True
    auto_save: bool = True
    backup_retention_days: int = 30
    
    # File inclusion settings
    max_file_size_mb: int = 2
    allowed_file_types: List[str] = field(default_factory=lambda: [
        "text", "code", "config", "data", "markup"
    ])
    
    # Export settings
    default_export_format: str = "html"
    include_metadata_in_exports: bool = True
    
    # Logging configuration
    log_level: str = "INFO"
    log_to_file: bool = True
    log_api_calls: bool = True
    
    # Performance settings
    request_timeout: Optional[int] = None  # Will be set based on model if None
    max_retries: int = 3
    retry_delay: float = 1.0
    
    # Timestamps
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    
    # Configuration version for migration
    config_version: str = "1.0"

    def __post_init__(self):
        """Post-initialization validation and setup"""
        # Set updated timestamp
        self.updated_at = datetime.now().isoformat()
        
        # Validate and set defaults based on model
        self._validate_and_set_model_defaults()
        
        # Validate configuration values
        self._validate_config()

    def _validate_and_set_model_defaults(self):
        """Set model-specific defaults and validate model selection"""
        # Define supported models here to avoid circular import
        SUPPORTED_MODELS = {
            "claude-3-7-sonnet-20250219": {
                "name": "Claude 3.7 Sonnet",
                "max_output_tokens": 64000,
                "timeout": 300
            },
            "claude-sonnet-4-20250514": {
                "name": "Claude Sonnet 4",
                "max_output_tokens": 64000,
                "timeout": 300
            },
            "claude-3-7-sonnet-beta-128k": {
                "name": "Claude 3.7 Sonnet Beta 128k",
                "max_output_tokens": 128000,
                "timeout": 300,
                "beta_header": "output-128k-2025-02-19"
            },
            "claude-sonnet-4-beta-1m": {
                "name": "Claude Sonnet 4 Beta 1M",
                "max_output_tokens": 64000,
                "timeout": 600,
                "beta_header": "context-1m-2025-08-07"
            }
        }
        
        if self.model not in SUPPORTED_MODELS:
            raise ValueError(f"Unsupported model: {self.model}")
        
        model_info = SUPPORTED_MODELS[self.model]
        
        # Set max_tokens if not specified
        if self.max_tokens is None:
            self.max_tokens = model_info.get("max_output_tokens", 4096)
        
        # Set request timeout if not specified
        if self.request_timeout is None:
            self.request_timeout = model_info.get("timeout", 300)
        
        # Ensure max_tokens doesn't exceed model limits
        max_allowed = model_info.get("max_output_tokens", 4096)
        if self.max_tokens > max_allowed:
            self.max_tokens = max_allowed

    def _validate_config(self):
        """Validate configuration parameters"""
        # Temperature validation
        if not 0.0 <= self.temperature <= 2.0:
            raise ValueError("Temperature must be between 0.0 and 2.0")
        
        # Top-p validation
        if not 0.0 <= self.top_p <= 1.0:
            raise ValueError("Top-p must be between 0.0 and 1.0")
        
        # Penalty validation (for compatibility)
        if not 0.0 <= self.frequency_penalty <= 2.0:
            raise ValueError("Frequency penalty must be between 0.0 and 2.0")
        
        if not 0.0 <= self.presence_penalty <= 2.0:
            raise ValueError("Presence penalty must be between 0.0 and 2.0")
        
        # Positive integer validations
        if self.max_history_size <= 0:
            raise ValueError("Max history size must be positive")
        
        if self.max_tokens is not None and self.max_tokens <= 0:
            raise ValueError("Max tokens must be positive")
        
        if self.max_retries < 0:
            raise ValueError("Max retries cannot be negative")
        
        if self.retry_delay < 0:
            raise ValueError("Retry delay cannot be negative")
        
        if self.max_file_size_mb <= 0:
            raise ValueError("Max file size must be positive")
        
        # String validations
        valid_log_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if self.log_level.upper() not in valid_log_levels:
            raise ValueError(f"Log level must be one of: {valid_log_levels}")
        
        valid_export_formats = ["json", "txt", "md", "html"]
        if self.default_export_format not in valid_export_formats:
            raise ValueError(f"Default export format must be one of: {valid_export_formats}")

    def update_from_dict(self, updates: Dict[str, Any]) -> List[str]:
        """
        Update configuration from dictionary
        
        Args:
            updates: Dictionary of configuration updates
            
        Returns:
            List of warnings/errors encountered during update
        """
        warnings = []
        
        for key, value in updates.items():
            if hasattr(self, key):
                try:
                    # Special handling for certain fields
                    if key in ["created_at"] and getattr(self, key):
                        # Don't overwrite creation timestamp if it exists
                        continue
                    
                    setattr(self, key, value)
                except Exception as e:
                    warnings.append(f"Failed to set {key}: {e}")
            else:
                warnings.append(f"Unknown configuration key: {key}")
        
        # Re-validate after updates
        try:
            self._validate_config()
            self.updated_at = datetime.now().isoformat()
        except Exception as e:
            warnings.append(f"Validation failed after update: {e}")
        
        return warnings

    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the current model"""
        # Define supported models here to avoid circular import
        SUPPORTED_MODELS = {
            "claude-3-7-sonnet-20250219": {
                "name": "Claude 3.7 Sonnet",
                "max_output_tokens": 64000,
                "timeout": 300,
                "context_window": 200000
            },
            "claude-sonnet-4-20250514": {
                "name": "Claude Sonnet 4",
                "max_output_tokens": 64000,
                "timeout": 300,
                "context_window": 200000
            },
            "claude-3-7-sonnet-beta-128k": {
                "name": "Claude 3.7 Sonnet Beta 128k",
                "max_output_tokens": 128000,
                "timeout": 300,
                "beta_header": "output-128k-2025-02-19",
                "context_window": 200000
            },
            "claude-sonnet-4-beta-1m": {
                "name": "Claude Sonnet 4 Beta 1M",
                "max_output_tokens": 64000,
                "timeout": 600,
                "beta_header": "context-1m-2025-08-07",
                "context_window": 1000000
            }
        }
        return SUPPORTED_MODELS.get(self.model, {})

    def is_beta_model(self) -> bool:
        """Check if the current model is a beta model"""
        return self.get_model_info().get("beta_header") is not None

    def get_context_window(self) -> int:
        """Get the context window size for the current model"""
        return self.get_model_info().get("context_window", 200000)

    def get_effective_timeout(self) -> int:
        """Get the effective timeout for API requests"""
        if self.request_timeout:
            return self.request_timeout
        return self.get_model_info().get("timeout", 300)

    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary"""
        return asdict(self)

    def to_yaml_dict(self) -> Dict[str, Any]:
        """Convert configuration to YAML-friendly dictionary"""
        data = self.to_dict()
        
        # Add comments/descriptions for YAML output
        yaml_data = {
            "# Claude Agent Configuration": None,
            "# Model Settings": None,
            "model": data["model"],
            "temperature": data["temperature"],
            "max_tokens": data["max_tokens"],
            "system_prompt": data["system_prompt"],
            "stream": data["stream"],
            
            "# Advanced Parameters": None,
            "top_p": data["top_p"],
            "max_history_size": data["max_history_size"],
            
            "# Interface Settings": None,
            "color_output": data["color_output"],
            "auto_save": data["auto_save"],
            
            "# File Handling": None,
            "max_file_size_mb": data["max_file_size_mb"],
            "allowed_file_types": data["allowed_file_types"],
            
            "# Export Settings": None,
            "default_export_format": data["default_export_format"],
            "include_metadata_in_exports": data["include_metadata_in_exports"],
            
            "# Logging": None,
            "log_level": data["log_level"],
            "log_to_file": data["log_to_file"],
            "log_api_calls": data["log_api_calls"],
            
            "# Performance": None,
            "request_timeout": data["request_timeout"],
            "max_retries": data["max_retries"],
            "retry_delay": data["retry_delay"],
            
            "# Metadata": None,
            "created_at": data["created_at"],
            "updated_at": data["updated_at"],
            "config_version": data["config_version"]
        }
        
        # Remove None values (comments)
        return {k: v for k, v in yaml_data.items() if v is not None}

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'AgentConfig':
        """Create configuration from dictionary"""
        # Filter out unknown keys
        valid_keys = {f.name for f in cls.__dataclass_fields__.values()}
        filtered_data = {k: v for k, v in data.items() if k in valid_keys}
        
        return cls(**filtered_data)

    @classmethod
    def from_env(cls, prefix: str = "CLAUDE_") -> Dict[str, Any]:
        """
        Extract configuration values from environment variables
        
        Args:
            prefix: Environment variable prefix (default: "CLAUDE_")
            
        Returns:
            Dictionary of configuration values found in environment
        """
        env_config = {}
        
        # Map environment variables to config fields
        env_mappings = {
            f"{prefix}MODEL": "model",
            f"{prefix}TEMPERATURE": ("temperature", float),
            f"{prefix}MAX_TOKENS": ("max_tokens", int),
            f"{prefix}SYSTEM_PROMPT": "system_prompt",
            f"{prefix}STREAM": ("stream", lambda x: x.lower() in ["true", "1", "yes"]),
            f"{prefix}MAX_HISTORY_SIZE": ("max_history_size", int),
            f"{prefix}LOG_LEVEL": "log_level",
            f"{prefix}REQUEST_TIMEOUT": ("request_timeout", int),
            f"{prefix}MAX_RETRIES": ("max_retries", int),
            f"{prefix}COLOR_OUTPUT": ("color_output", lambda x: x.lower() in ["true", "1", "yes"]),
        }
        
        for env_var, config_field in env_mappings.items():
            value = os.getenv(env_var)
            if value is not None:
                if isinstance(config_field, tuple):
                    field_name, converter = config_field
                    try:
                        env_config[field_name] = converter(value)
                    except (ValueError, TypeError) as e:
                        print(f"Warning: Invalid value for {env_var}: {e}")
                else:
                    env_config[config_field] = value
        
        return env_config

    def __repr__(self) -> str:
        """String representation of configuration"""
        model_info = self.get_model_info()
        model_name = model_info.get("name", self.model)
        is_beta = " (Beta)" if self.is_beta_model() else ""
        
        return (f"AgentConfig(model='{model_name}{is_beta}', "
                f"temperature={self.temperature}, "
                f"max_tokens={self.max_tokens}, "
                f"stream={self.stream})")


class ConfigManager:
    """Manager for configuration files and validation"""
    
    @staticmethod
    def load_config_file(config_path: str) -> AgentConfig:
        """Load configuration from YAML file"""
        import yaml
        from pathlib import Path
        
        config_file = Path(config_path)
        if not config_file.exists():
            return AgentConfig()
        
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f) or {}
            
            # Merge with environment variables
            env_config = AgentConfig.from_env()
            data.update(env_config)
            
            return AgentConfig.from_dict(data)
            
        except Exception as e:
            print(f"Warning: Failed to load config from {config_path}: {e}")
            print("Using default configuration.")
            return AgentConfig()
    
    @staticmethod
    def save_config_file(config: AgentConfig, config_path: str) -> bool:
        """Save configuration to YAML file"""
        import yaml
        from pathlib import Path
        
        try:
            config_file = Path(config_path)
            config_file.parent.mkdir(parents=True, exist_ok=True)
            
            with open(config_file, 'w', encoding='utf-8') as f:
                yaml.dump(
                    config.to_yaml_dict(), 
                    f, 
                    default_flow_style=False, 
                    allow_unicode=True,
                    sort_keys=False
                )
            
            return True
            
        except Exception as e:
            print(f"Error: Failed to save config to {config_path}: {e}")
            return False
    
    @staticmethod
    def validate_config_file(config_path: str) -> List[str]:
        """Validate configuration file and return any issues"""
        issues = []
        
        try:
            config = ConfigManager.load_config_file(config_path)
            # If we got here without exception, the config is valid
            return issues
            
        except Exception as e:
            issues.append(f"Configuration validation failed: {e}")
            return issues
    
    @staticmethod
    def migrate_config(old_config: Dict[str, Any], target_version: str = "1.0") -> AgentConfig:
        """Migrate configuration from older versions"""
        # For now, just handle basic migration
        # In the future, this could handle more complex migrations
        
        # Handle old key names or structure changes
        if "max_completion_tokens" in old_config:
            old_config["max_tokens"] = old_config.pop("max_completion_tokens")
        
        if "enable_streaming" in old_config:
            old_config["stream"] = old_config.pop("enable_streaming")
        
        # Set target version
        old_config["config_version"] = target_version
        
        return AgentConfig.from_dict(old_config)