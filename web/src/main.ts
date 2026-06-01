import { fetchFatigueData, fetchRecommendations, createDataPoller } from './api';
import { DoctorList } from './components/DoctorList';
import { FatigueChart } from './components/FatigueChart';
import { RecommendationPanel } from './components/RecommendationPanel';
import { FatigueIndex, ScheduleRecommendation } from './types';

let fatigueData: FatigueIndex[] = [];
let recommendations: ScheduleRecommendation[] = [];

function updateUI() {
  const doctorListEl = document.getElementById('doctor-list');
  const chartEl = document.getElementById('chart');
  const recsEl = document.getElementById('recommendations');
  const statusEl = document.getElementById('status');
  const lastUpdateEl = document.getElementById('last-update');

  if (doctorListEl) doctorListEl.innerHTML = DoctorList({ data: fatigueData });
  if (chartEl) chartEl.innerHTML = FatigueChart({ data: fatigueData });
  if (recsEl) recsEl.innerHTML = RecommendationPanel({ recommendations });

  if (statusEl) statusEl.textContent = `共 ${fatigueData.length} 名医生`;
  if (lastUpdateEl) lastUpdateEl.textContent = new Date().toLocaleTimeString();
}

async function loadData() {
  try {
    fatigueData = await fetchFatigueData();
    recommendations = await fetchRecommendations();
    updateUI();
  } catch (error) {
    console.error('Failed to load data:', error);
    const statusEl = document.getElementById('status');
    if (statusEl) statusEl.textContent = '数据加载失败';
  }
}

// 初始化
loadData();
// 每30秒轮询更新
createDataPoller((data) => {
  fatigueData = data;
  updateUI();
}, 30000);