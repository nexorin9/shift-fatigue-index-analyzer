import { FatigueIndex, RiskLevel } from '../types';

interface DoctorListProps {
  data: FatigueIndex[];
}

export function DoctorList({ data }: DoctorListProps) {
  const sorted = [...data].sort((a, b) => b.index_value - a.index_value);

  const getRiskColor = (level: RiskLevel): string => {
    switch (level) {
      case RiskLevel.LOW: return '#22c55e';
      case RiskLevel.MEDIUM: return '#eab308';
      case RiskLevel.HIGH: return '#ef4444';
      case RiskLevel.CRITICAL: return '#dc2626';
      default: return '#6b7280';
    }
  };

  if (data.length === 0) {
    return `
      <div class="doctor-list">
        <p class="no-data">暂无数据</p>
      </div>
    `;
  }

  return `
    <div class="doctor-list">
      <table>
        <thead>
          <tr>
            <th>排名</th>
            <th>工号</th>
            <th>疲劳指数</th>
            <th>风险等级</th>
            <th>7天工作量</th>
            <th>连续值班</th>
            <th>近7天夜班</th>
          </tr>
        </thead>
        <tbody>
          ${sorted.map((fi, i) => `
            <tr style="border-left: 4px solid ${getRiskColor(fi.risk_level)}">
              <td>${i + 1}</td>
              <td>${fi.doctor_id}</td>
              <td>${fi.index_value.toFixed(1)}</td>
              <td style="color: ${getRiskColor(fi.risk_level)}">${fi.risk_level}</td>
              <td>${fi.features.weighted_workload_7d.toFixed(1)}</td>
              <td>${fi.features.continuous_shift_days}天</td>
              <td>${fi.features.night_shift_count_7d}次</td>
            </tr>
          `).join('')}
        </tbody>
      </table>
    </div>
  `;
}