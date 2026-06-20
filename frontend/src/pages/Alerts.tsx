import { useEffect, useState } from "react";
import { api } from "../services/api";

export function Alerts() {
  const [rows, setRows] = useState<Array<Record<string, unknown>>>([]);
  useEffect(() => { api.alerts().then(setRows).catch(() => setRows([])); }, []);
  return (
    <section className="space-y-4">
      <h2 className="text-3xl font-bold">Alerts</h2>
      {rows.map((row) => (
        <article className="panel" key={String(row.alert_id)}>
          <div className="flex justify-between"><span className="font-semibold">{String(row.title)}</span><span>{String(row.severity)}</span></div>
          <p className="mt-2 text-sm text-slate-400">{String(row.message)}</p>
        </article>
      ))}
    </section>
  );
}
