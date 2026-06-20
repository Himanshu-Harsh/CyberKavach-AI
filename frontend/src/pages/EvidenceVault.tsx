import { FormEvent, useEffect, useState } from "react";
import { CaseSelector } from "../components/CaseSelector";
import { api } from "../services/api";
import type { Evidence } from "../types";

async function sha256(file: File) {
  const digest = await crypto.subtle.digest("SHA-256", await file.arrayBuffer());
  return Array.from(new Uint8Array(digest)).map((byte) => byte.toString(16).padStart(2, "0")).join("");
}

export function EvidenceVault({ caseId, setCaseId }: { caseId: string; setCaseId: (caseId: string) => void }) {
  const [file, setFile] = useState<File | null>(null);
  const [message, setMessage] = useState("");
  const [evidence, setEvidence] = useState<Evidence[]>([]);
  const load = () => {
    if (caseId) api.evidence(caseId).then(setEvidence).catch(() => setEvidence([]));
  };
  useEffect(load, [caseId]);
  async function submit(event: FormEvent) {
    event.preventDefault();
    if (!file || !caseId) return;
    const form = new FormData();
    form.set("case_id", caseId);
    form.set("client_sha256", await sha256(file));
    form.set("file", file);
    const result = await api.uploadEvidence(form);
    setMessage(`Uploaded ${result.filename} (${result.artifact_type})`);
    load();
  }
  return (
    <div className="grid gap-6 lg:grid-cols-[420px_1fr]">
      <form className="panel h-fit" onSubmit={submit}>
        <h2 className="text-3xl font-bold">Evidence Vault</h2>
        <div className="mt-6"><CaseSelector caseId={caseId} setCaseId={setCaseId} /></div>
        <input className="field mt-6" type="file" onChange={(event) => setFile(event.target.files?.[0] || null)} />
        <button className="btn mt-4" disabled={!file || !caseId}>Upload with SHA-256 verification</button>
        {message && <p className="mt-4 text-kavach-cyan">{message}</p>}
      </form>
      <section className="panel">
        <h3 className="font-semibold">Evidence Files</h3>
        <div className="mt-4 grid gap-3">
          {evidence.map((item) => (
            <article key={item.evidence_id} className="rounded bg-slate-950 p-3 text-sm">
              <div className="flex justify-between"><span>{item.filename}</span><span>{item.artifact_type}</span></div>
              <p className="mt-2 break-all text-slate-400">SHA-256: {item.sha256_hash}</p>
            </article>
          ))}
        </div>
      </section>
    </div>
  );
}
