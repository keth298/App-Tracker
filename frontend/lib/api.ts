import axios from "axios";

export const api = axios.create({
  baseURL: "http://localhost:8000",
  headers: { "Content-Type": "application/json" },
});

export type Status =
  | "saved"
  | "applied"
  | "oa"
  | "interview"
  | "offer"
  | "rejected";

export interface Application {
  id: number;
  company: string;
  role: string;
  status: Status;
  source?: string;
  posting_url?: string;
  location?: string;
  comp?: string;
  date_saved: string;
  date_applied?: string;
  deadline?: string;
  notes?: string;
  job_description?: string;
  fit_score?: number;
}

export interface ApplicationCreate {
  company: string;
  role: string;
  status?: Status;
  source?: string;
  posting_url?: string;
  location?: string;
  comp?: string;
  date_applied?: string;
  deadline?: string;
  notes?: string;
  job_description?: string;
}

export interface Profile {
  id: number;
  name: string;
  email?: string;
  phone?: string;
  linkedin?: string;
  github?: string;
  portfolio?: string;
  education?: string;
  experience?: string;
  skills?: string;
  clearance?: string;
  rotc?: boolean;
}

export const STATUS_LABELS: Record<Status, string> = {
  saved: "Saved",
  applied: "Applied",
  oa: "OA",
  interview: "Interview",
  offer: "Offer",
  rejected: "Rejected",
};

export const STATUS_COLORS: Record<Status, string> = {
  saved: "bg-slate-100 text-slate-700",
  applied: "bg-blue-100 text-blue-700",
  oa: "bg-purple-100 text-purple-700",
  interview: "bg-amber-100 text-amber-700",
  offer: "bg-green-100 text-green-700",
  rejected: "bg-red-100 text-red-700",
};
