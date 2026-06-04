export interface Reading {
  id: number;
  device_id: string;
  sensor: string;
  value: number;
  unit: string;
  recorded_at: string;
  alert: boolean;
}

export interface SensorStat {
  sensor: string;
  count: number;
  latest: number | null;
  minimum: number | null;
  maximum: number | null;
  average: number | null;
  alerts: number;
}
