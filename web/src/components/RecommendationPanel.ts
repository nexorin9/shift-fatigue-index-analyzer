import { ScheduleRecommendation } from '../types';

interface RecommendationPanelProps {
  recommendations: ScheduleRecommendation[];
}

export function RecommendationPanel({ recommendations }: RecommendationPanelProps) {
  if (recommendations.length === 0) {
    return `
      <div class="recommendation-panel">
        <h2>排班优化建议</h2>
        <p class="no-alert">当前排班无需调整</p>
      </div>
    `;
  }

  return `
    <div class="recommendation-panel">
      <h2>排班优化建议</h2>
      <ul class="recommendation-list">
        ${recommendations.map(rec => `
          <li class="recommendation-item">
            <span class="doctor-id">${rec.doctor_id}</span>
            <span class="current-index">当前指数: ${rec.current_index.toFixed(1)}</span>
            <span class="suggested-shifts">建议: ${rec.recommended_shifts.join('/')}</span>
            <p class="reason">${rec.reason}</p>
          </li>
        `).join('')}
      </ul>
    </div>
  `;
}