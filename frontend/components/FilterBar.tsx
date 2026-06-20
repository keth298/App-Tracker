"use client";
import { Status, STATUS_LABELS } from "@/lib/api";

const ALL_STATUSES: (Status | "all")[] = ["all", "saved", "applied", "oa", "interview", "offer", "rejected"];

interface Props {
  status: Status | "all";
  company: string;
  onStatusChange: (s: Status | "all") => void;
  onCompanyChange: (c: string) => void;
}

export function FilterBar({ status, company, onStatusChange, onCompanyChange }: Props) {
  return (
    <div className="flex flex-wrap gap-3 items-center">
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
