"""疲劳指数计算引擎测试"""
import pytest
from datetime import date, timedelta
from src.models import FatigueFeatures, WorkloadType, ShiftType, RiskLevel
from src.fatigue_engine import FatigueIndexEngine
from src.config import FatigueConfig, DEFAULT_WEIGHTS

@pytest.fixture
def engine():
    return FatigueIndexEngine()

@pytest.fixture
def config():
    return FatigueConfig(
        workload_weights=DEFAULT_WEIGHTS["workload"],
        time_decay=DEFAULT_WEIGHTS["time_decay"],
        fatigue_factors=DEFAULT_WEIGHTS["fatigue_factors"],
        thresholds=DEFAULT_WEIGHTS["thresholds"]
    )

def test_low_risk_index(engine):
    """低风险：工作量低，无连续值班"""
    features = FatigueFeatures(
        doctor_id="D001",
        weighted_workload_7d=30.0,
        continuous_shift_days=0,
        special_case_count=0,
        night_shift_count_7d=0,
        overtime_hours_7d=0
    )
    result = engine.calculate(features)
    assert result.risk_level == RiskLevel.LOW
    assert result.index_value < 30

def test_high_risk_index(engine):
    """高风险：连续值班+夜班多+加班多"""
    features = FatigueFeatures(
        doctor_id="D002",
        weighted_workload_7d=150.0,
        continuous_shift_days=3,
        special_case_count=3,
        night_shift_count_7d=4,
        overtime_hours_7d=15
    )
    result = engine.calculate(features)
    assert result.index_value >= 70
    assert result.risk_level in (RiskLevel.HIGH, RiskLevel.CRITICAL)

def test_continuous_shift_penalty(engine):
    """连续值班惩罚测试"""
    features1 = FatigueFeatures(
        doctor_id="D003",
        weighted_workload_7d=50.0,
        continuous_shift_days=0,
        special_case_count=0,
        night_shift_count_7d=0,
        overtime_hours_7d=0
    )
    features2 = FatigueFeatures(
        doctor_id="D004",
        weighted_workload_7d=50.0,
        continuous_shift_days=2,
        special_case_count=0,
        night_shift_count_7d=0,
        overtime_hours_7d=0
    )
    result1 = engine.calculate(features1)
    result2 = engine.calculate(features2)
    # 连续2天值班应该增加约30分
    assert result2.index_value > result1.index_value

def test_batch_calculate(engine):
    """批量计算测试"""
    features_list = [
        FatigueFeatures(
            doctor_id=f"D{i:03d}",
            weighted_workload_7d=50.0 + i * 10,
            continuous_shift_days=i % 3,
            special_case_count=i % 2,
            night_shift_count_7d=i % 4,
            overtime_hours_7d=i * 2
        )
        for i in range(5)
    ]
    results = engine.batch_calculate(features_list)
    assert len(results) == 5
    assert all(hasattr(r, 'index_value') for r in results)
