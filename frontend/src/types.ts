export type Officer = {
  officer_id: string;
  name: string;
  rank: string;
  role: "ADMIN" | "SENIOR_IO" | "JUNIOR_IO" | "READ_ONLY";
  badge_number: string;
};

export type Case = {
  case_id: string;
  complaint_id?: string | null;
  crime_type: string;
  status: string;
  assigned_officer_id: string;
  source: string;
  narrative: string;
  amount_lost: string;
  fund_recovery_deadline?: string | null;
  created_at: string;
  victims: Array<{ victim_id: string; name: string; phone: string; aadhaar?: string | null; address_tehsil: string }>;
  suspects: Array<{ suspect_id: string; name?: string | null; phone?: string | null }>;
  entities: Entity[];
  evidence: Evidence[];
};

export type Entity = {
  entity_id: string;
  entity_type: string;
  entity_value: string;
  source: string;
};

export type Evidence = {
  evidence_id: string;
  case_id: string;
  filename: string;
  sha256_hash: string;
  file_type: string;
  artifact_type: string;
  evidence_type: string;
  size_bytes: number;
  malware_status: string;
  uploaded_at: string;
};

export type ForensicJob = {
  job_id: string;
  case_id: string;
  evidence_id: string;
  status: string;
  prompt: string;
  execution_plan: { steps?: Array<Record<string, unknown>> };
  tools_used: string[];
  progress_percent: number;
  risk_level?: string | null;
  confidence_score?: string | null;
  ai_summary_hi?: string | null;
  ai_summary_en?: string | null;
  errors: string[];
};

export type IOC = {
  ioc_id: string;
  ioc_type: string;
  ioc_value: string;
  threat_level: string;
  source_tool: string;
};
