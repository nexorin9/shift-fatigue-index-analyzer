"""排班优化建议引擎"""
from typing import List, Dict, Tuple
from .models import FatigueIndex, RiskLevel, ShiftType, ScheduleRecommendation

class ScheduleOptimizer:
    def __init__(self):
        self.max_acceptable_fatigue = 50.0  # 可接受的疲劳指数上限
        self.critical_fatigue = 70.0         # 危险阈值

    def generate_recommendations(self,
                                 fatigue_indices: List[FatigueIndex],
                                 current_schedule: Dict[str, ShiftType] = None
                                 ) -> List[ScheduleRecommendation]:
        """生成排班优化建议"""
        recommendations = []

        # 按疲劳指数排序，高风险优先处理
        sorted_indices = sorted(fatigue_indices, key=lambda x: x.index_value, reverse=True)

        for fi in sorted_indices:
            if fi.index_value < self.max_acceptable_fatigue:
                continue

            current = fi.index_value
            suggested_shifts = []
            reason_parts = []

            # 连续值班问题
            if fi.features.continuous_shift_days >= 2:
                suggested_shifts.append(ShiftType.REST)
                reason_parts.append(f"连续值班{fi.features.continuous_shift_days}天")

            # 夜班过多
            if fi.features.night_shift_count_7d >= 3:
                suggested_shifts.append(ShiftType.DAY)
                reason_parts.append(f"近7天夜班{fi.features.night_shift_count_7d}次")

            # 高疲劳指数
            if current >= self.critical_fatigue:
                suggested_shifts.append(ShiftType.REST)
                reason_parts.append(f"疲劳指数过高({current:.1f})")

            if not suggested_shifts:
                suggested_shifts = [ShiftType.DAY]
                reason_parts.append("建议调整工作量")

            recommendations.append(ScheduleRecommendation(
                doctor_id=fi.doctor_id,
                current_index=current,
                recommended_shifts=suggested_shifts,
                reason="；".join(reason_parts)
            ))

        return recommendations

    def calculate_fairness_score(self, fatigue_indices: List[FatigueIndex]) -> float:
        """计算排班公平性得分（标准差，越低越公平）"""
        if not fatigue_indices:
            return 0.0

        values = [fi.index_value for fi in fatigue_indices]
        mean = sum(values) / len(values)
        variance = sum((x - mean) ** 2 for x in values) / len(values)
        std_dev = variance ** 0.5

        # 将标准差转换为0-100的公平性分数（标准差越小越公平）
        fairness = max(0, 100 - std_dev)
        return round(fairness, 2)

    def get_high_risk_doctors(self, fatigue_indices: List[FatigueIndex]) -> List[FatigueIndex]:
        """获取高风险医生列表"""
        return [fi for fi in fatigue_indices if fi.risk_level in (RiskLevel.HIGH, RiskLevel.CRITICAL)]