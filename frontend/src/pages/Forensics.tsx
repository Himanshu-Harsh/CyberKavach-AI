import { FormEvent, useEffect, useState } from "react";
import { CaseSelector } from "../components/CaseSelector";
import { api } from "../services/api";
import type { Evidence, ForensicJob, IOC } from "../types";

export function Forensics({ caseId, setCaseId }: { caseId: string; setCaseId: (caseId: string) => void }) {
  const [evidence, setEvidence] = useState<Evidence[]>([]);
  const [jobs, setJobs] = useState<ForensicJob[]>([]);
  const [iocs, setIocs] = useState<IOC[]>([]);
  const [selectedEvidence, setSelectedEvidence] = useState("");
  const [prompt, setPrompt] = useState("Analyze this artifact for cybercrime evidence and IOCs.");
  const load = () => {
    if (caseId) {
      api.evidence(caseId).then(setEvidence).catch(() => setEvidence([]));
      api.iocs(caseId).then(setIocs).catch(() => setIocs([]));
    }
    api.jobs().then(setJobs).catch(() => setJobs([]));
  };
  useEffect(load, [caseId]);
  async function submit(event: FormEvent) {
    event.preventDefault();
    await api.submitJob({ case_id: caseId, evidence_id: selectedEvidence, prompt, external_calls_enabled: true });
    load();
  }
  async function download(jobId: string) {
    const blob = await api.reportBlob(jobId);
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = `${jobId}-forensic-report.pdf`;
    anchor.click();
    URL.revokeObjectURL(url);
  }
  return (
    <div className="space-y-6">
      <h2 className="text-3xl font-bold">AI Forensics</h2>
      <form className="panel grid gap-4" onSubmit={submit}>
        <CaseSelector caseId={caseId} setCaseId={setCaseId} />
        <select className="field" value={selectedEvidence} onChange={(event) => setSelectedEvidence(event.target.value)} required>
          <option value="">Select evidence</option>
          {evidence.map((item) => <option key={item.evidence_id} value={item.evidence_id}>{item.filename} · {item.artifact_type}</option>)}
        </select>
        <textarea className="field h-24" value={prompt} onChange={(event) => setPrompt(event.target.value)} />
        <button className="btn w-fit" disabled={!caseId}>Submit ForensIQ Job</button>
      </form>
      <section className="grid gap-4">
        {jobs.map((job) => (
          <article className="panel" key={job.job_id}>
            <div className="flex justify-between"><span>{job.job_id}</span><span>{job.status} · {job.progress_percent}%</span></div>
            <p className="mt-2 text-sm text-slate-400">{job.ai_summary_en || job.prompt}</p>
            <pre className="mt-3 overflow-auto rounded bg-slate-950 p-3 text-xs">{JSON.stringify(job.execution_plan, null, 2)}</pre>
            {job.progress_percent === 100 && (
              <button className="btn mt-3" onClick={() => download(job.job_id)}>Download Report</button>
            )}
          </article>
        ))}
      </section>
      <section className="panel">
        <h3 className="font-semibold">Extracted IOCs</h3>
        <div className="mt-3 grid gap-2">
          {iocs.map((ioc) => <div key={ioc.ioc_id} className="rounded bg-slate-950 p-2 text-sm">{ioc.ioc_type}: {ioc.ioc_value} · {ioc.threat_level}</div>)}
        </div>
      </section>
    </div>
  );
}
