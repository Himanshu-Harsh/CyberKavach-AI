import { useEffect, useState } from "react";
import { api } from "../services/api";
import type { Case } from "../types";

export function CaseSelector({
  caseId,
  setCaseId,
  label = "Selected case"
}: {
  caseId: string;
  setCaseId: (caseId: string) => void;
  label?: string;
}) {
  const [cases, setCases] = useState<Case[]>([]);
  useEffect(() => {
    api.cases().then((items) => {
      setCases(items);
      if (!caseId && items[0]) setCaseId(items[0].case_id);
    }).catch(() => setCases([]));
  }, []);
  return (
    <label className="block">
      <span className="text-sm text-slate-400">{label}</span>
      <select className="field mt-2" value={caseId} onChange={(event) => setCaseId(event.target.value)}>
        <option value="">Choose a case</option>
        {cases.map((item) => (
          <option key={item.case_id} value={item.case_id}>
            {item.case_id} · {item.crime_type}
          </option>
        ))}
      </select>
    </label>
  );
}
