"""配置加载模块"""
import os
import json
import yaml
from pathlib import Path
from typing import Any, Dict, Optional
from dataclasses import asdict
from .config import FatigueConfig, DEFAULT_WEIGHTS, load_config

class ConfigLoader:
    """配置加载器，支持多来源优先级：环境变量 > 命令行 > 配置文件"""
    def __init__(self, config_path: Optional[str] = None):
        self.config_path = config_path
        self._config: Optional[FatigueConfig] = None

    def load(self) -> FatigueConfig:
        """加载配置"""
        if self._config is not None:
            return self._config

        # 先加载默认/文件配置
        if self.config_path and Path(self.config_path).exists():
            self._config = self._load_from_file(self.config_path)
        else:
            self._config = load_config()
        # 用环境变量覆盖
        self._config = self._apply_env_overrides(self._config)

        return self._config

    def _load_from_file(self, path: str) -> FatigueConfig:
        """从文件加载配置"""
        ext = Path(path).suffix.lower()
        with open(path, 'r', encoding='utf-8') as f:
            if ext in ['.yaml', '.yml']:
                data = yaml.safe_load(f)
            elif ext == '.json':
                data = json.load(f)
            else:
                raise ValueError(f"Unsupported config file format: {ext}")

        return FatigueConfig(
            workload_weights=data.get("workload_weights", DEFAULT_WEIGHTS["workload"]),
            time_decay=data.get("time_decay", DEFAULT_WEIGHTS["time_decay"]),
            fatigue_factors=data.get("fatigue_factors", DEFAULT_WEIGHTS["fatigue_factors"]),
            thresholds=data.get("thresholds", DEFAULT_WEIGHTS["thresholds"])
        )

    def _apply_env_overrides(self, config: FatigueConfig) -> FatigueConfig:
        """应用环境变量覆盖"""
        # 支持通过环境变量覆盖阈值
        if os.getenv("FATIGUE_THRESHOLD_LOW"):
            config.thresholds["low"] = int(os.getenv("FATIGUE_THRESHOLD_LOW"))
        if os.getenv("FATIGUE_THRESHOLD_MEDIUM"):
            config.thresholds["medium"] = int(os.getenv("FATIGUE_THRESHOLD_MEDIUM"))
        if os.getenv("FATIGUE_THRESHOLD_HIGH"):
            config.thresholds["high"] = int(os.getenv("FATIGUE_THRESHOLD_HIGH"))

        return config

    def get_config_dict(self) -> Dict[str, Any]:
        """获取配置字典"""
        config = self.load()
        return asdict(config)