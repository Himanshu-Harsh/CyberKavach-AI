import { FormEvent, useEffect, useState } from "react";
import { api } from "../services/api";
import type { Case } from "../types";
import { CaseDetail } from "./CaseDetail";

export function Cases({ caseId, setCaseId }: { caseId: string; setCaseId: (caseId: string) => void }) {
  const [cases, setCases] = useState<Case[]>([]);
  const [narrative, setNarrative] = useState("");
  const [entity, setEntity] = useState("");
  const [victimPhone, setVictimPhone] = useState("");

  const load = () => api.cases().then(setCases).catch(() => setCases([]));
  useEffect(load, []);

  async function submit(event: FormEvent) {
    event.preventDefault();
    const payload = {
      crime_type: "UPI Fraud",
      narrative,
      amount_lost: 0,
      victim: { name: "Victim", phone: victimPhone, address_tehsil: "Unknown" },
      entities: [{ entity_type: "PHONE", entity_value: entity }]
    };
    await api.createCase(payload);
    setNarrative("");
    setEntity("");
    load();
  }

  return (
    <div className="grid gap-6 xl:grid-cols-[420px_1fr_360px]">
      <section className="space-y-4">
        <h2 className="text-3xl font-bold">Cases</h2>
        {cases.map((item) => (
          <button key={item.case_id} className={`panel block w-full text-left ${caseId === item.case_id ? "border-kavach-cyan" : ""}`} onClick={() => setCaseId(item.case_id)}>
            <div className="flex justify-between"><span className="font-semibold">{item.case_id}</span><span>{item.status}</span></div>
            <p className="mt-2 text-kavach-cyan">{item.crime_type}</p>
            <p className="mt-1 text-sm text-slate-400">{item.narrative.slice(0, 160)}</p>
          </button>
        ))}
      </section>
      <CaseDetail item={cases.find((item) => item.case_id === caseId) || null} />
      <form className="panel h-fit" onSubmit={submit}>
        <h3 className="font-semibold">Manual Case Entry</h3>
        <label className="mt-4 block text-sm">Narrative</label>
        <textarea className="field mt-2 h-32" value={narrative} onChange={(event) => setNarrative(event.target.value)} minLength={50} required />
        <label className="mt-4 block text-sm">Victim phone</label>
        <input className="field mt-2" value={victimPhone} onChange={(event) => setVictimPhone(event.target.value)} required />
        <label className="mt-4 block text-sm">Entity phone</label>
        <input className="field mt-2" value={entity} onChange={(event) => setEntity(event.target.value)} required />
        <button className="btn mt-5">Create Case</button>
      </form>
    </div>
  );
}
