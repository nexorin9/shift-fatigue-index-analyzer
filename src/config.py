"""疲劳指数计算配置"""
from dataclasses import dataclass
from typing import Dict
import yaml

# 默认权重配置（可被 config.yaml 覆盖）
DEFAULT_WEIGHTS = {
    "workload": {
        "surgery": 3.0,       # 手术权重最高
        "outpatient": 1.0,    # 门诊权重
        "inpatient": 1.5,     # 住院权重
        "emergency": 2.0,     # 急诊权重
    },
    "time_decay": {
        "day_1": 1.0,    # 今天
        "day_2": 0.9,    # 昨天
        "day_3": 0.8,
        "day_4": 0.7,
        "day_5": 0.6,
        "day_6": 0.4,
        "day_7": 0.2,
    },
    "fatigue_factors": {
        "continuous_shift_penalty": 15.0,      # 每连续一天加的疲劳值
        "night_shift_penalty": 10.0,           # 每次夜班额外疲劳
        "special_case_penalty": 5.0,            # 每个特殊病例
        "overtime_penalty": 2.0,                # 每小时加班
    },
    "thresholds": {
        "low": 30,
        "medium": 50,
        "high": 70,
    }
}

@dataclass
class FatigueConfig:
    workload_weights: Dict
    time_decay: Dict
    fatigue_factors: Dict
    thresholds: Dict

def load_config(config_path: str = "config.yaml") -> FatigueConfig:
    """加载配置文件"""
    import os
    if not os.path.exists(config_path):
        return FatigueConfig(
            workload_weights=DEFAULT_WEIGHTS["workload"],
            time_decay=DEFAULT_WEIGHTS["time_decay"],
            fatigue_factors=DEFAULT_WEIGHTS["fatigue_factors"],
            thresholds=DEFAULT_WEIGHTS["thresholds"]
        )

    with open(config_path, 'r', encoding='utf-8') as f:
        config_data = yaml.safe_load(f)

    return FatigueConfig(
        workload_weights=config_data.get("workload_weights", DEFAULT_WEIGHTS["workload"]),
        time_decay=config_data.get("time_decay", DEFAULT_WEIGHTS["time_decay"]),
        fatigue_factors=config_data.get("fatigue_factors", DEFAULT_WEIGHTS["fatigue_factors"]),
        thresholds=config_data.get("thresholds", DEFAULT_WEIGHTS["thresholds"])
    )
