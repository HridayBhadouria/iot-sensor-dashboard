import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { Reading } from "../lib/types";

interface Props {
  readings: Reading[];
}

// Plots the recent history of each sensor on a shared time axis.
export default function LiveChart({ readings }: Props) {
  const sensors = Array.from(new Set(readings.map((r) => r.sensor)));
  const colors: Record<string, string> = {
    temperature: "#fb7185",
    humidity: "#38bdf8",
    soil_moisture: "#34d399",
  };

  // Group readings into rows keyed by timestamp so each sensor is one line.
  const byTime = new Map<string, Record<string, number | string>>();
  for (const r of readings) {
    const t = new Date(r.recorded_at + "Z").toLocaleTimeString();
    const row = byTime.get(t) ?? { time: t };
    row[r.sensor] = r.value;
    byTime.set(t, row);
  }
  const data = Array.from(byTime.values());

  if (data.length === 0) {
    return <p style={{ color: "var(--muted)" }}>Waiting for readings…</p>;
  }

  return (
    <ResponsiveContainer width="100%" height={280}>
      <LineChart data={data} margin={{ top: 8, right: 16, bottom: 0, left: -16 }}>
        <CartesianGrid stroke="#243149" strokeDasharray="3 3" />
        <XAxis dataKey="time" stroke="#93a1bd" fontSize={12} minTickGap={32} />
        <YAxis stroke="#93a1bd" fontSize={12} />
        <Tooltip
          contentStyle={{ background: "#131c31", border: "1px solid #243149", borderRadius: 10 }}
          labelStyle={{ color: "#e6edf6" }}
        />
        {sensors.map((s) => (
          <Line
            key={s}
            type="monotone"
            dataKey={s}
            stroke={colors[s] ?? "#a78bfa"}
            strokeWidth={2}
            dot={false}
            connectNulls
            isAnimationActive={false}
          />
        ))}
      </LineChart>
    </ResponsiveContainer>
  );
}
