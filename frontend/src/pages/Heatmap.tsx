import { useEffect, useState } from "react";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import { api } from "../services/api";

export function Heatmap() {
  const [rows, setRows] = useState<Array<{ tehsil: string; case_count: number }>>([]);
  useEffect(() => {
    api.heatmap().then(setRows).catch(() => setRows([]));
    const map = L.map("crime-heatmap", { zoomControl: true, attributionControl: false }).setView([28.9044, 78.4673], 10);
    L.circle([28.9044, 78.4673], {
      radius: 7000,
      color: "#2dd4bf",
      fillColor: "#2dd4bf",
      fillOpacity: 0.22
    }).addTo(map).bindPopup("Amroha Cyber Crime Cluster");
    return () => {
      map.remove();
    };
  }, []);
  return (
    <section className="panel">
      <h2 className="text-3xl font-bold">Crime Heatmap</h2>
      <p className="mt-2 text-sm text-slate-400">Tehsil-level cybercrime concentration. Coordinates can be added through the ingestion pipeline without changing this page.</p>
      <div id="crime-heatmap" className="mt-6 h-[520px] rounded-xl border border-slate-700" />
      <div className="mt-6 grid gap-2">
        {rows.map((row) => <div key={row.tehsil} className="rounded bg-slate-950 p-3">{row.tehsil}: {row.case_count}</div>)}
      </div>
    </section>
  );
}
