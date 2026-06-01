"""疲劳指数计算引擎"""
from typing import List
from .models import FatigueFeatures, FatigueIndex, RiskLevel, Doctor
from .config import FatigueConfig, DEFAULT_WEIGHTS

class FatigueIndexEngine:
    def __init__(self, config: FatigueConfig = None):
        self.config = config or FatigueConfig(
            workload_weights=DEFAULT_WEIGHTS["workload"],
            time_decay=DEFAULT_WEIGHTS["time_decay"],
            fatigue_factors=DEFAULT_WEIGHTS["fatigue_factors"],
            thresholds=DEFAULT_WEIGHTS["thresholds"]
        )

        # 基准值（用于标准化）
        self.baseline_workload = 100.0  # 基准7天加权工作量
        self.baseline_index = 50.0      # 基准指数

    def calculate(self, features: FatigueFeatures) -> FatigueIndex:
        """计算疲劳指数"""
        factors = self.config.fatigue_factors

        # 基础分（基于工作量，0-60分）
        workload_score = min(60.0, (features.weighted_workload_7d / self.baseline_workload) * 60)

        # 连续值班惩罚（每连续1天+15分，封顶30分）
        continuous_penalty = min(30.0, features.continuous_shift_days * factors["continuous_shift_penalty"])

        # 夜班惩罚（每次+10分，封顶20分）
        night_penalty = min(20.0, features.night_shift_count_7d * factors["night_shift_penalty"])

        # 特殊病例惩罚（每个+5分，封顶15分）
        special_penalty = min(15.0, features.special_case_count * factors["special_case_penalty"])

        # 加班惩罚（每小时+2分，封顶15分）
        overtime_penalty = min(15.0, features.overtime_hours_7d * factors["overtime_penalty"])

        # 总分（0-100）
        total_score = workload_score + continuous_penalty + night_penalty + special_penalty + overtime_penalty
        total_score = min(100.0, max(0.0, total_score))

        # 风险等级
        risk_level = self._get_risk_level(total_score)

        # 建议
        suggestions = self._generate_suggestions(features, total_score, risk_level)

        return FatigueIndex(
            doctor_id=features.doctor_id,
            index_value=round(total_score, 1),
            risk_level=risk_level,
            features=features,
            suggestions=suggestions
        )

    def _get_risk_level(self, index: float) -> RiskLevel:
        """根据指数确定风险等级"""
        if index < 30:
            return RiskLevel.LOW
        elif index < 50:
            return RiskLevel.MEDIUM
        elif index < 70:
            return RiskLevel.HIGH
        else:
            return RiskLevel.CRITICAL

    def _generate_suggestions(self, features: FatigueFeatures,
                             index: float,
                             risk_level: RiskLevel) -> List[str]:
        """生成改进建议"""
        suggestions = []

        if features.continuous_shift_days >= 2:
            suggestions.append(f"建议安排连续值班不超过2天，当前{features.continuous_shift_days}天")

        if features.night_shift_count_7d >= 3:
            suggestions.append(f"近7天夜班{features.night_shift_count_7d}次，建议减少")

        if features.overtime_hours_7d >= 10:
            suggestions.append(f"近7天加班{features.overtime_hours_7d:.0f}小时，建议调整工作量")

        if features.special_case_count >= 3:
            suggestions.append(f"近期特殊病例较多({features.special_case_count}例)，建议关注")

        if index >= 70:
            suggestions.append("【高风险】建议立即调整排班，优先安排休息")
        elif index >= 50:
            suggestions.append("【中风险】建议密切关注，适时安排调休")

        if not suggestions:
            suggestions.append("当前状态良好，可维持现有排班")

        return suggestions

    def batch_calculate(self, features_list: List[FatigueFeatures]) -> List[FatigueIndex]:
        """批量计算"""
        return [self.calculate(f) for f in features_list]