export enum WorkloadType {
  SURGERY = "surgery",
  OUTPATIENT = "outpatient",
  INPATIENT = "inpatient",
  EMERGENCY = "emergency"
}

export enum ShiftType {
  DAY = "day",
  NIGHT = "night",
  REST = "rest",
  ON_CALL = "on_call"
}

export enum RiskLevel {
  LOW = "low",
  MEDIUM = "medium",
  HIGH = "high",
  CRITICAL = "critical"
}

export interface FatigueFeatures {
  doctor_id: string;
  weighted_workload_7d: number;
  continuous_shift_days: number;
  special_case_count: number;
  night_shift_count_7d: number;
  overtime_hours_7d: number;
}

export interface FatigueIndex {
  doctor_id: string;
  index_value: number;
  risk_level: RiskLevel;
  features: FatigueFeatures;
  suggestions: string[];
}

export interface ScheduleRecommendation {
  doctor_id: string;
  current_index: number;
  recommended_shifts: ShiftType[];
  reason: string;
}

export interface ApiResponse<T> {
  data: T;
  lastUpdate: string;
}