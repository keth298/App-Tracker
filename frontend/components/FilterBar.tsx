"use client";
import { Status, STATUS_LABELS, Term, TERMS } from "@/lib/api";

const ALL_STATUSES: (Status | "all")[] = ["all", "saved", "applied", "oa", "interview", "offer", "rejected"];

interface Props {
  status: Status | "all";
  company: string;
  term: Term | "all";
  onStatusChange: (s: Status | "all") => void;
  onCompanyChange: (c: string) => void;
  onTermChange: (t: Term | "all") => void;
}

export function FilterBar({
  status,
  company,
  term,
  onStatusChange,
  onCompanyChange,
  onTermChange,
}: Props) {
  return (
    <div className="flex flex-wrap gap-3 items-center">
      <select
        className="input text-sm w-44"
        value={term}
        onChange={(e) => onTermChange(e.target.value as Term | "all")}
      >
        <option value="all">All</option>
        {TERMS.map((t) => (
          <option key={t} value={t}>
            {t}
          </option>
        ))}
      </select>
      <div className="flex rounded-lg border border-gray-200 overflow-hidden bg-white">
        {ALL_STATUSES.map((s) => (
          <button
            key={s}
            onClick={() => onStatusChange(s)}
            className={`px-3 py-1.5 text-xs font-medium transition-colors ${
              status === s
                ? "bg-blue-600 text-white"
                : "text-gray-600 hover:bg-gray-50"
            }`}
          >
            {s === "all" ? "All" : STATUS_LABELS[s]}
          </button>
        ))}
      </div>
      <input
        className="input text-sm w-48"
        placeholder="Filter by company..."
        value={company}
        onChange={(e) => onCompanyChange(e.target.value)}
      />
    </div>
  );
}
