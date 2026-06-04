import type { Reading, SensorStat } from "./types";

// Same-origin in dev (Vite proxy) and in prod when served behind one host.
const BASE = import.meta.env.VITE_API_BASE ?? "";

export async function fetchReadings(limit = 30): Promise<Reading[]> {
  const res = await fetch(`${BASE}/api/readings?limit=${limit}`);
  if (!res.ok) throw new Error(`readings request failed: ${res.status}`);
  return res.json();
}

export async function fetchStats(): Promise<SensorStat[]> {
  const res = await fetch(`${BASE}/api/stats`);
  if (!res.ok) throw new Error(`stats request failed: ${res.status}`);
  return res.json();
}

export function openReadingSocket(onReading: (reading: Reading) => void): WebSocket {
  const proto = location.protocol === "https:" ? "wss" : "ws";
  const ws = new WebSocket(`${proto}://${location.host}/ws`);
  ws.onmessage = (event) => onReading(JSON.parse(event.data) as Reading);
  return ws;
}
