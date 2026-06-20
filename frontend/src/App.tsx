import { useEffect, useState } from "react";
import { Layout } from "./components/Layout";
import { api } from "./services/api";
import type { Officer } from "./types";
import { Alerts } from "./pages/Alerts";
import { Cases } from "./pages/Cases";
import { Dashboard } from "./pages/Dashboard";
import { EvidenceVault } from "./pages/EvidenceVault";
import { FIR } from "./pages/FIR";
import { Forensics } from "./pages/Forensics";
import { Graph } from "./pages/Graph";
import { Heatmap } from "./pages/Heatmap";
import { Login } from "./pages/Login";

type Page = "dashboard" | "cases" | "evidence" | "forensics" | "fir" | "graph" | "heatmap" | "alerts";

export default function App() {
  const [officer, setOfficer] = useState<Officer | null>(null);
  const [page, setPage] = useState<Page>("dashboard");
  const [caseId, setCaseId] = useState("");

  useEffect(() => {
    api.me().then(setOfficer).catch(() => undefined);
  }, []);

  if (!officer) return <Login onLogin={setOfficer} />;

  return (
    <Layout officer={officer} page={page} setPage={setPage}>
      {page === "dashboard" && <Dashboard />}
      {page === "cases" && <Cases caseId={caseId} setCaseId={setCaseId} />}
      {page === "evidence" && <EvidenceVault caseId={caseId} setCaseId={setCaseId} />}
      {page === "forensics" && <Forensics caseId={caseId} setCaseId={setCaseId} />}
      {page === "fir" && <FIR caseId={caseId} setCaseId={setCaseId} />}
      {page === "graph" && <Graph caseId={caseId} setCaseId={setCaseId} />}
      {page === "heatmap" && <Heatmap />}
      {page === "alerts" && <Alerts />}
    </Layout>
  );
}
