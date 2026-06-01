"""数据模型测试"""
import pytest
from datetime import date
from src.models import (
    Doctor, WorkloadRecord, ShiftRecord, FatigueFeatures,
    FatigueIndex, RiskLevel, WorkloadType, ShiftType
)

def test_doctor_creation():
    """医生模型创建测试"""
    doctor = Doctor(id="D001", name="张明", dept="心内科", title="主任医师")
    assert doctor.id == "D001"
    assert doctor.name == "张明"
    assert doctor.dept == "心内科"

def test_workload_record():
    """工作量记录测试"""
    record = WorkloadRecord(
        doctor_id="D001",
        date=date.today(),
        workload_type=WorkloadType.SURGERY,
        value=3.0
    )
    assert record.doctor_id == "D001"
    assert record.workload_type == WorkloadType.SURGERY
    assert record.value == 3.0

def test_shift_record():
    """排班记录测试"""
    record = ShiftRecord(
        doctor_id="D001",
        date=date.today(),
        shift_type=ShiftType.NIGHT
    )
    assert record.shift_type == ShiftType.NIGHT
    assert record.is_continious == False

def test_fatigue_features_defaults():
    """疲劳特征默认值的测试"""
    features = FatigueFeatures(doctor_id="D001")
    assert features.weighted_workload_7d == 0.0
    assert features.continuous_shift_days == 0
    assert features.special_case_count == 0

def test_risk_level_from_index():
    """风险等级判定测试"""
    from src.models import risk_level_from_index
    assert risk_level_from_index(20) == RiskLevel.LOW
    assert risk_level_from_index(40) == RiskLevel.MEDIUM
    assert risk_level_from_index(60) == RiskLevel.HIGH
    assert risk_level_from_index(85) == RiskLevel.CRITICAL

def test_workload_type_enum():
    """工作量类型枚举测试"""
    assert WorkloadType.SURGERY.value == "surgery"
    assert WorkloadType.OUTPATIENT.value == "outpatient"
    assert WorkloadType.INPATIENT.value == "inpatient"
    assert WorkloadType.EMERGENCY.value == "emergency"

def test_shift_type_enum():
    """排班类型枚举测试"""
    assert ShiftType.DAY.value == "day"
    assert ShiftType.NIGHT.value == "night"
    assert ShiftType.REST.value == "rest"
    assert ShiftType.ON_CALL.value == "on_call"

def test_risk_level_enum():
    """风险等级枚举测试"""
    assert RiskLevel.LOW.value == "low"
    assert RiskLevel.MEDIUM.value == "medium"
    assert RiskLevel.HIGH.value == "high"
    assert RiskLevel.CRITICAL.value == "critical"

def test_fatigue_index_creation():
    """疲劳指数创建测试"""
    features = FatigueFeatures(
        doctor_id="D001",
        weighted_workload_7d=100.0,
        continuous_shift_days=2,
        special_case_count=1,
        night_shift_count_7d=2,
        overtime_hours_7d=5.0
    )
    index = FatigueIndex(
        doctor_id="D001",
        index_value=65.5,
        risk_level=RiskLevel.HIGH,
        features=features,
        suggestions=["建议减少连续值班"]
    )
    assert index.doctor_id == "D001"
    assert index.index_value == 65.5
    assert index.risk_level == RiskLevel.HIGH
    assert len(index.suggestions) == 1