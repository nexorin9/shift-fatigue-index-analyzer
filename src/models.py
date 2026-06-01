"""数据模型定义"""
from dataclasses import dataclass, field
from typing import List, Dict, Optional
from datetime import date, datetime
from enum import Enum

class WorkloadType(Enum):
    SURGERY = "surgery"       # 手术台次
    OUTPATIENT = "outpatient" # 门诊人次
    INPATIENT = "inpatient"   # 住院分管患者数
    EMERGENCY = "emergency"   # 急诊人次

class ShiftType(Enum):
    DAY = "day"       # 白班
    NIGHT = "night"   # 夜班
    REST = "rest"     # 休息
    ON_CALL = "on_call" # 值班

class RiskLevel(Enum):
    LOW = "low"       # 低风险
    MEDIUM = "medium" # 中风险
    HIGH = "high"     # 高风险
    CRITICAL = "critical" # 极高风险

@dataclass
class Doctor:
    id: str
    name: str
    dept: str
    title: str  # 职称：主任医师/副主任医师/主治医师/住院医师

@dataclass
class WorkloadRecord:
    doctor_id: str
    date: date
    workload_type: WorkloadType
    value: float

@dataclass
class ShiftRecord:
    doctor_id: str
    date: date
    shift_type: ShiftType
    is_continious: bool = False  # 是否连续

@dataclass
class FatigueFeatures:
    doctor_id: str
    weighted_workload_7d: float = 0.0    # 7天加权工作量
    continuous_shift_days: int = 0       # 连续值班天数
    special_case_count: int = 0          # 特殊病例数（危重/手术并发症等）
    night_shift_count_7d: int = 0        # 近7天夜班次数
    overtime_hours_7d: float = 0.0       # 近7天加班时长

@dataclass
class FatigueIndex:
    doctor_id: str
    index_value: float  # 0-100
    risk_level: RiskLevel
    features: FatigueFeatures
    suggestions: List[str] = field(default_factory=list)

@dataclass
class ScheduleRecommendation:
    doctor_id: str
    current_index: float
    recommended_shifts: List[ShiftType]
    reason: str

def risk_level_from_index(index: float) -> RiskLevel:
    if index < 30:
        return RiskLevel.LOW
    elif index < 50:
        return RiskLevel.MEDIUM
    elif index < 70:
        return RiskLevel.HIGH
    else:
        return RiskLevel.CRITICAL