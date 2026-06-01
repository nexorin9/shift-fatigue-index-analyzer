import { FatigueIndex, ScheduleRecommendation, ApiResponse } from './types';

const API_BASE = process.env.API_URL || 'http://localhost:3001';

export async function fetchFatigueData(): Promise<FatigueIndex[]> {
  const response = await fetch(`${API_BASE}/api/fatigue`);
  const data: ApiResponse<FatigueIndex[]> = await response.json();
  return data.data;
}

export async function fetchRecommendations(): Promise<ScheduleRecommendation[]> {
  const response = await fetch(`${API_BASE}/api/recommendations`);
  const data: ApiResponse<ScheduleRecommendation[]> = await response.json();
  return data.data;
}

export async function fetchHealth(): Promise<{ status: string; timestamp: string }> {
  const response = await fetch(`${API_BASE}/api/health`);
  return response.json();
}

// 轮询更新
export function createDataPoller(callback: (data: FatigueIndex[]) => void, interval = 30000) {
  const poll = async () => {
    try {
      const data = await fetchFatigueData();
      callback(data);
    } catch (error) {
      console.error('Polling error:', error);
    }
  };

  poll(); // 立即执行一次
  return setInterval(poll, interval);
}