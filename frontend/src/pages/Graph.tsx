import { useEffect, useRef, useState } from "react";
import { Network } from "vis-network/standalone";
import { CaseSelector } from "../components/CaseSelector";
import { api } from "../services/api";

export function Graph({ caseId, setCaseId }: { caseId: string; setCaseId: (caseId: string) => void }) {
  const ref = useRef<HTMLDivElement>(null);
  const [message, setMessage] = useState("");
  useEffect(() => {
    if (!caseId || !ref.current) {
      setMessage("Choose a case to view linked entities and IOCs.");
      return;
    }
    api.graph(caseId).then((payload) => {
      setMessage("");
      new Network(
        ref.current as HTMLDivElement,
        {
          nodes: payload.nodes as any[],
          edges: payload.edges as any[]
        },
        {
          nodes: { shape: "dot", color: "#2dd4bf", font: { color: "#e5edf7" } },
          edges: { color: "#64748b", font: { color: "#cbd5e1" } },
          physics: { stabilization: true }
        }
      );
    }).catch((err) => setMessage(err instanceof Error ? err.message : "Graph load failed"));
  }, [caseId]);
  return (
    <section className="panel">
      <h2 className="text-3xl font-bold">Graph Intelligence</h2>
      <div className="mt-6 max-w-xl"><CaseSelector caseId={caseId} setCaseId={setCaseId} /></div>
      {message && <p className="mt-3 text-slate-400">{message}</p>}
      <div ref={ref} className="mt-6 h-[620px] rounded-xl border border-slate-700 bg-slate-950" />
    </section>
  );
}
