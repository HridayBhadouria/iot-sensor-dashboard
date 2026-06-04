import type { Reading } from "../lib/types";

interface Props {
  readings: Reading[];
}

export default function FeedTable({ readings }: Props) {
  return (
    <table>
      <thead>
        <tr>
          <th>Time</th>
          <th>Device</th>
          <th>Sensor</th>
          <th>Value</th>
          <th>Status</th>
        </tr>
      </thead>
      <tbody>
        {readings.map((r) => (
          <tr key={r.id} className={r.alert ? "row-alert" : ""}>
            <td>{new Date(r.recorded_at + "Z").toLocaleTimeString()}</td>
            <td>{r.device_id}</td>
            <td>{r.sensor}</td>
            <td>
              {r.value} {r.unit}
            </td>
            <td>
              <span className={`badge ${r.alert ? "bad" : "good"}`}>
                {r.alert ? "ALERT" : "ok"}
              </span>
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
