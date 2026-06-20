import { FormEvent, useEffect, useState } from "react";
import { CaseSelector } from "../components/CaseSelector";
import { api } from "../services/api";
import type { ForensicJob } from "../types";

export function FIR({ caseId, setCaseId }: { caseId: string; setCaseId: (caseId: string) => void }) {
  const [jobIds, setJobIds] = useState("");
  const [result, setResult] = useState("");
  const [jobs, setJobs] = useState<ForensicJob[]>([]);
  useEffect(() => {
    api.jobs().then((items) => setJobs(items.filter((job) => job.case_id === caseId))).catch(() => setJobs([]));
  }, [caseId]);
  async function submit(event: FormEvent) {
    event.preventDefault();
    const response = await api.fir({ case_id: caseId, forensic_job_ids: jobIds.split(",").map((x) => x.trim()).filter(Boolean) });
    setResult(`Draft ${response.draft_id} generated with SHA-256 ${response.sha256_hash}`);
  }
  return (
    <form className="panel max-w-2xl" onSubmit={submit}>
      <h2 className="text-3xl font-bold">FIR Draft</h2>
      <div className="mt-6"><CaseSelector caseId={caseId} setCaseId={setCaseId} /></div>
      <label className="mt-6 block text-sm">Forensic job IDs to include</label>
      <input className="field mt-2" value={jobIds} onChange={(event) => setJobIds(event.target.value)} placeholder="job_x, job_y" />
      <div className="mt-3 grid gap-2">
        {jobs.map((job) => (
          <button type="button" className="rounded bg-slate-950 p-2 text-left text-sm" key={job.job_id} onClick={() => setJobIds((current) => current ? `${current},${job.job_id}` : job.job_id)}>
            {job.job_id} · {job.status} · {job.risk_level || "UNKNOWN"}
          </button>
        ))}
      </div>
      <button className="btn mt-4" disabled={!caseId}>Generate DOCX</button>
      {result && <p className="mt-4 text-kavach-cyan">{result}</p>}
    </form>
  );
}
