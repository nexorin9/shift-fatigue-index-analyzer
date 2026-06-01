"""集成测试：验证完整流程"""
import pytest
from datetime import date, timedelta
from src.workload_reader import WorkloadReader, MockDataGenerator
from src.shift_reader import ShiftReader
from src.feature_extractor import FatigueFeatureExtractor
from src.fatigue_engine import FatigueIndexEngine
from src.schedule_optimizer import ScheduleOptimizer

@pytest.fixture
def mock_data():
    """准备模拟数据"""
    mock_gen = MockDataGenerator(seed=42)
    doctors = {d.id: d for d in mock_gen.generate_doctors(6)}

    all_workload = []
    all_shifts = []
    for doc_id in list(doctors.keys())[:3]:
        all_workload.extend(mock_gen.generate_workload(doc_id, 14))

    from src.models import ShiftRecord, ShiftType
    from datetime import timedelta
    today = date.today()
    for doc_id in list(doctors.keys())[:3]:
        for d in range(7):
            current = today - timedelta(days=d)
            shift_type = ShiftType.ON_CALL if d < 2 else ShiftType.DAY
            all_shifts.append(ShiftRecord(
                doctor_id=doc_id,
                date=current,
                shift_type=shift_type
            ))

    return doctors, all_workload, all_shifts

def test_full_pipeline(mock_data):
    """完整流程测试"""
    doctors, workload, shifts = mock_data
    extractor = FatigueFeatureExtractor()
    engine = FatigueIndexEngine()
    optimizer = ScheduleOptimizer()

    fatigue_indices = []
    for doctor_id in list(doctors.keys())[:3]:
        features = extractor.extract(doctor_id, workload, shifts)
        index = engine.calculate(features)
        fatigue_indices.append(index)

    assert len(fatigue_indices) == 3
    assert all(0 <= fi.index_value <= 100 for fi in fatigue_indices)

    recommendations = optimizer.generate_recommendations(fatigue_indices)
    fairness = optimizer.calculate_fairness_score(fatigue_indices)

    assert 0 <= fairness <= 100
    assert isinstance(recommendations, list)

def test_mock_data_generator():
    """模拟数据生成器测试"""
    mock_gen = MockDataGenerator(seed=123)
    doctors = mock_gen.generate_doctors(5)
    assert len(doctors) == 5

    workload = mock_gen.generate_workload("D001", days=7)
    assert len(workload) > 0
    assert all(w.doctor_id == "D001" for w in workload)

def test_schedule_optimizer_high_risk(mock_data):
    """高风险医生识别测试"""
    doctors, workload, shifts = mock_data
    extractor = FatigueFeatureExtractor()
    engine = FatigueIndexEngine()
    optimizer = ScheduleOptimizer()

    fatigue_indices = []
    for doctor_id in list(doctors.keys())[:3]:
        features = extractor.extract(doctor_id, workload, shifts)
        index = engine.calculate(features)
        fatigue_indices.append(index)

    high_risk = optimizer.get_high_risk_doctors(fatigue_indices)
    # 高风险医生的疲劳指数应该 >= 70
    for hr in high_risk:
        assert hr.index_value >= 70 or hr.risk_level.value in ['high', 'critical']