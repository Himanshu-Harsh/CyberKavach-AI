import { useEffect, useState } from "react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api } from "../services/api";
import type { Case, ForensicJob } from "../types";

export function Dashboard() {
  const [cases, setCases] = useState<Case[]>([]);
  const [jobs, setJobs] = useState<ForensicJob[]>([]);
  useEffect(() => {
    api.cases().then(setCases).catch(() => setCases([]));
    api.jobs().then(setJobs).catch(() => setJobs([]));
  }, []);
  const byCrime = Object.values(cases.reduce<Record<string, { name: string; count: number }>>((acc, item) => {
    acc[item.crime_type] = acc[item.crime_type] || { name: item.crime_type, count: 0 };
    acc[item.crime_type].count += 1;
    return acc;
  }, {}));
  return (
    <div className="space-y-6">
      <h2 className="text-3xl font-bold">Command Dashboard</h2>
      <div className="grid grid-cols-3 gap-4">
        <div className="panel"><p className="text-slate-400">Open Cases</p><p className="text-4xl font-bold">{cases.length}</p></div>
        <div className="panel"><p className="text-slate-400">Forensic Jobs</p><p className="text-4xl font-bold">{jobs.length}</p></div>
        <div className="panel"><p className="text-slate-400">High Risk</p><p className="text-4xl font-bold">{jobs.filter((job) => job.risk_level === "HIGH").length}</p></div>
      </div>
      <div className="panel h-80">
        <ResponsiveContainer>
          <BarChart data={byCrime}>
            <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
            <XAxis dataKey="name" stroke="#cbd5e1" />
            <YAxis stroke="#cbd5e1" />
            <Tooltip />
            <Bar dataKey="count" fill="#2dd4bf" />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
