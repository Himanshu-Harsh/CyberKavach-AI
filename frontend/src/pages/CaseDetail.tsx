import type { Case } from "../types";

export function CaseDetail({ item }: { item: Case | null }) {
  if (!item) {
    return <section className="panel"><p className="text-slate-400">Select a case to inspect details.</p></section>;
  }
  return (
    <section className="panel">
      <div className="flex items-start justify-between gap-4">
        <div>
          <h3 className="text-xl font-semibold">{item.case_id}</h3>
          <p className="mt-1 text-kavach-cyan">{item.crime_type} · {item.source}</p>
        </div>
        <span className="rounded-full bg-slate-950 px-3 py-1 text-sm">{item.status}</span>
      </div>
      <dl className="mt-5 grid gap-3 text-sm md:grid-cols-2">
        <div><dt className="text-slate-400">Complaint ID</dt><dd>{item.complaint_id || "—"}</dd></div>
        <div><dt className="text-slate-400">Amount Lost</dt><dd>₹{item.amount_lost}</dd></div>
        <div><dt className="text-slate-400">Assigned Officer</dt><dd>{item.assigned_officer_id}</dd></div>
        <div><dt className="text-slate-400">72h Deadline</dt><dd>{item.fund_recovery_deadline || "—"}</dd></div>
      </dl>
      <h4 className="mt-6 font-semibold">Narrative</h4>
      <p className="mt-2 whitespace-pre-wrap text-sm text-slate-300">{item.narrative}</p>
      <h4 className="mt-6 font-semibold">Victims</h4>
      <div className="mt-2 grid gap-2">
        {item.victims.map((victim) => (
          <div key={victim.victim_id} className="rounded bg-slate-950 p-2 text-sm">
            {victim.name} · {victim.phone} · {victim.address_tehsil}
          </div>
        ))}
      </div>
      <h4 className="mt-6 font-semibold">Suspects</h4>
      <div className="mt-2 grid gap-2">
        {item.suspects.length === 0 && <p className="text-sm text-slate-500">No suspects recorded.</p>}
        {item.suspects.map((suspect) => (
          <div key={suspect.suspect_id} className="rounded bg-slate-950 p-2 text-sm">
            {suspect.name || "Unknown"} · {suspect.phone || "No phone"}
          </div>
        ))}
      </div>
      <h4 className="mt-6 font-semibold">Entities</h4>
      <div className="mt-2 grid gap-2">
        {item.entities.map((entity) => (
          <div key={entity.entity_id} className="rounded bg-slate-950 p-2 text-sm">
            {entity.entity_type}: {entity.entity_value}
          </div>
        ))}
      </div>
      <h4 className="mt-6 font-semibold">Evidence</h4>
      <div className="mt-2 grid gap-2">
        {item.evidence.map((evidence) => (
          <div key={evidence.evidence_id} className="rounded bg-slate-950 p-2 text-sm">
            {evidence.filename} · {evidence.artifact_type} · {evidence.sha256_hash.slice(0, 16)}…
          </div>
        ))}
      </div>
    </section>
  );
}
