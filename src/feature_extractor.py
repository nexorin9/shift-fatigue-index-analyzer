"""疲劳特征提取器"""
from typing import List, Dict
from datetime import date, timedelta
from collections import defaultdict
from .models import (
    FatigueFeatures, WorkloadRecord, ShiftRecord,
    WorkloadType, ShiftType, Doctor
)
from .workload_reader import WorkloadReader
from .shift_reader import ShiftReader
from .config import FatigueConfig, DEFAULT_WEIGHTS

class FatigueFeatureExtractor:
    def __init__(self, config: FatigueConfig = None):
        self.config = config or FatigueConfig(
            workload_weights=DEFAULT_WEIGHTS["workload"],
            time_decay=DEFAULT_WEIGHTS["time_decay"],
            fatigue_factors=DEFAULT_WEIGHTS["fatigue_factors"],
            thresholds=DEFAULT_WEIGHTS["thresholds"]
        )

    def extract(self, doctor_id: str, workload_records: List[WorkloadRecord],
                 shift_records: List[ShiftRecord],
                 from_date: date = None) -> FatigueFeatures:
        """提取医生疲劳特征"""
        if from_date is None:
            from_date = date.today()

        # 计算7天加权工作量
        weighted_workload = self._calc_weighted_workload(
            doctor_id, workload_records, from_date
        )

        # 计算连续值班天数
        continuous_days = self._calc_continuous_shifts(
            doctor_id, shift_records, from_date
        )

        # 统计特殊病例数
        special_cases = self._calc_special_cases(
            doctor_id, workload_records, from_date
        )

        # 统计近7天夜班次数
        night_shifts = self._count_night_shifts(
            doctor_id, shift_records, from_date
        )

        # 估算加班时长（通过工作时间异常推断）
        overtime = self._estimate_overtime(
            doctor_id, workload_records, from_date
        )

        return FatigueFeatures(
            doctor_id=doctor_id,
            weighted_workload_7d=weighted_workload,
            continuous_shift_days=continuous_days,
            special_case_count=special_cases,
            night_shift_count_7d=night_shifts,
            overtime_hours_7d=overtime
        )

    def _calc_weighted_workload(self, doctor_id: str,
                               records: List[WorkloadRecord],
                               from_date: date) -> float:
        """计算7天加权工作量"""
        weights = self.config.workload_weights
        time_decay = self.config.time_decay

        total = 0.0
        for d in range(7):
            current_date = from_date - timedelta(days=d)
            decay = time_decay.get(f"day_{d+1}", 0.5)

            day_records = [r for r in records
                          if r.doctor_id == doctor_id and r.date == current_date]

            for r in day_records:
                weight = weights.get(r.workload_type, 1.0)
                total += r.value * weight * decay

        return total

    def _calc_continuous_shifts(self, doctor_id: str,
                              records: List[ShiftRecord],
                              from_date: date) -> int:
        """计算连续值班天数"""
        doc_shifts = [r for r in records if r.doctor_id == doctor_id]
        doc_shifts.sort(key=lambda x: x.date, reverse=True)

        if not doc_shifts:
            return 0

        # 从今天往前数连续值班天数
        continuous = 0
        expected_date = from_date

        for shift in doc_shifts:
            if shift.date == expected_date and shift.shift_type in (ShiftType.NIGHT, ShiftType.ON_CALL):
                continuous += 1
                expected_date = from_date - timedelta(days=continuous)
            elif shift.date < expected_date:
                break

        return continuous

    def _calc_special_cases(self, doctor_id: str,
                           records: List[WorkloadRecord],
                           from_date: date) -> int:
        """计算特殊病例数（简化版：通过工作量异常值推断）"""
        # 简化：工作量超过阈值视为特殊病例
        threshold = 30  # 简化假设
        count = 0

        for d in range(7):
            current_date = from_date - timedelta(days=d)
            day_records = [r for r in records
                          if r.doctor_id == doctor_id and r.date == current_date]

            for r in day_records:
                if r.workload_type == WorkloadType.SURGERY and r.value > 3:
                    count += 1
                elif r.workload_type == WorkloadType.EMERGENCY and r.value > 5:
                    count += 1

        return count

    def _count_night_shifts(self, doctor_id: str,
                           records: List[ShiftRecord],
                           from_date: date) -> int:
        """统计近7天夜班次数"""
        start_date = from_date - timedelta(days=7)

        count = 0
        for r in records:
            if r.doctor_id == doctor_id and start_date <= r.date < from_date:
                if r.shift_type in (ShiftType.NIGHT, ShiftType.ON_CALL):
                    count += 1

        return count

    def _estimate_overtime(self, doctor_id: str,
                          records: List[WorkloadRecord],
                          from_date: date) -> float:
        """估算加班时长（小时）"""
        # 简化：通过手术时长估算
        # 假设每台手术平均 2 小时，超出正常手术量视为加班
        start_date = from_date - timedelta(days=7)

        surgery_count = 0
        for r in records:
            if (r.doctor_id == doctor_id and
                r.workload_type == WorkloadType.SURGERY and
                start_date <= r.date < from_date):
                surgery_count += r.value

        # 正常每天 1-2 台手术，7天超过 10 台视为加班
        normal_max = 10
        extra_surgeries = max(0, surgery_count - normal_max)

        return extra_surgeries * 2.0  # 每台多出的手术按 2 小时算