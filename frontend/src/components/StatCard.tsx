import type { SensorStat } from "../lib/types";

const LABELS: Record<string, string> = {
  temperature: "Temperature",
  humidity: "Humidity",
  soil_moisture: "Soil moisture",
};

interface Props {
  stat: SensorStat;
  latestAlert: boolean;
}

export default function StatCard({ stat, latestAlert }: Props) {
  const label = LABELS[stat.sensor] ?? stat.sensor;
  return (
    <div className={`card${latestAlert ? " alert" : ""}`}>
      <div className="label">{label}</div>
      <div className="value">
        {stat.latest ?? "--"}
      </div>
      <div className="meta">
        <span>
          min {stat.minimum ?? "--"} · max {stat.maximum ?? "--"} · avg {stat.average ?? "--"}
        </span>
        <span className={`badge ${stat.alerts > 0 ? "bad" : "good"}`}>
          {stat.alerts} alert{stat.alerts === 1 ? "" : "s"}
        </span>
      </div>
    </div>
  );
}
