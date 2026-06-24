"use client";
import { Status, STATUS_LABELS, Term, TERMS } from "@/lib/api";

const ALL_STATUSES: (Status | "all")[] = [
  "all", "saved", "applied", "oa", "interview", "offer", "rejected",
];

interface Props {
  status: Status | "all";
  company: string;
  term: Term | "all";
  onStatusChange: (s: Status | "all") => void;
  onCompanyChange: (c: string) => void;
  onTermChange: (t: Term | "all") => void;
}

export function FilterBar({ status, company, term, onStatusChange, onCompanyChange, onTermChange }: Props) {
  return (
    <div className="flex flex-col gap-2">
      <div className="flex gap-1 flex-wrap">
        {ALL_STATUSES.map((s) => (
          <button
            key={s}
            onClick={() => onStatusChange(s)}
            className={`px-2.5 py-1 rounded-full text-xs font-medium transition-colors duration-150 ${
              status === s
                ? "bg-accent text-white"
                : "text-mid hover:bg-raised border border-stroke"
            }`}
          >
            {s === "all" ? "All" : STATUS_LABELS[s]}
          </button>
        ))}
      </div>
      <div className="flex gap-2">
        <input
          className="input flex-1 text-xs py-1.5"
          placeholder="Company…"
          value={company}
          onChange={(e) => onCompanyChange(e.target.value)}
        />
        <select
          className="input w-32 text-xs py-1.5"
          value={term}
          onChange={(e) => onTermChange(e.target.value as Term | "all")}
        >
          <option value="all">All terms</option>
          {TERMS.map((t) => (
            <option key={t} value={t}>{t}</option>
          ))}
        </select>
      </div>
    </div>
  );
}
