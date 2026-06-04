import { useEffect, useRef, useState } from "react";
import StatCard from "./components/StatCard";
import LiveChart from "./components/LiveChart";
import FeedTable from "./components/FeedTable";
import { fetchReadings, fetchStats, openReadingSocket } from "./lib/api";
import type { Reading, SensorStat } from "./lib/types";

const MAX_POINTS = 60;

export default function App() {
  const [readings, setReadings] = useState<Reading[]>([]);
  const [stats, setStats] = useState<SensorStat[]>([]);
  const [connected, setConnected] = useState(false);
  const socketRef = useRef<WebSocket | null>(null);

  // Initial load + live socket.
  useEffect(() => {
    fetchReadings(MAX_POINTS).then((rows) => setReadings(rows.reverse())).catch(() => {});
    fetchStats().then(setStats).catch(() => {});

    const ws = openReadingSocket((reading) => {
      setReadings((prev) => [...prev, reading].slice(-MAX_POINTS));
    });
    ws.onopen = () => setConnected(true);
    ws.onclose = () => setConnected(false);
    socketRef.current = ws;

    // Refresh aggregate stats on a timer (cheap, keeps the cards honest).
    const timer = setInterval(() => fetchStats().then(setStats).catch(() => {}), 4000);

    return () => {
      clearInterval(timer);
      ws.close();
    };
  }, []);

  // Most recent reading per sensor tells each card whether it is currently alerting.
  const latestAlertBySensor: Record<string, boolean> = {};
  for (const r of readings) latestAlertBySensor[r.sensor] = r.alert;

  const feed = [...readings].reverse().slice(0, 25);

  return (
    <div className="app">
      <header className="topbar">
        <div className="brand">
          <span style={{ fontSize: 26 }}>🌱</span>
          <div>
            <h1>IoT Sensor Dashboard</h1>
            <p>Live readings, history and threshold alerts</p>
          </div>
        </div>
        <span className="conn">
          <span className={`dot ${connected ? "live" : "down"}`} />
          {connected ? "Live" : "Disconnected"}
        </span>
      </header>

      <div className="grid">
        {stats.length === 0 && <p style={{ color: "var(--muted)" }}>No data yet — start the simulator.</p>}
        {stats.map((s) => (
          <StatCard key={s.sensor} stat={s} latestAlert={latestAlertBySensor[s.sensor] ?? false} />
        ))}
      </div>

      <h2 className="section-title">Recent history</h2>
      <div className="panel">
        <LiveChart readings={readings} />
      </div>

      <h2 className="section-title">Live feed</h2>
      <div className="panel">
        <FeedTable readings={feed} />
      </div>
    </div>
  );
}
