"use client";
import { Application } from "@/lib/api";
import { StatusBadge } from "./StatusBadge";
import { format } from "date-fns";

interface Props {
  apps: Application[];
  onSelect: (app: Application) => void;
}

export function ApplicationTable({ apps, onSelect }: Props) {
  if (apps.length === 0) {
    return (
      <div className="text-center py-16 text-gray-400">
        No applications yet. Add one or scrape a posting.
      </div>
    );
  }

  return (
    <div className="overflow-x-auto rounded-xl border border-gray-200 bg-white">
      <table className="w-full text-sm">
        <thead className="bg-gray-50 border-b border-gray-200">
          <tr>
            {["Company", "Role", "Status", "Location", "Deadline", "Score"].map((h) => (
              <th key={h} className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wide">
                {h}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-100">
          {apps.map((app) => (
            <tr
              key={app.id}
              className="hover:bg-blue-50 cursor-pointer transition-colors"
              onClick={() => onSelect(app)}
            >
              <td className="px-4 py-3 font-medium text-gray-900">{app.company}</td>
              <td className="px-4 py-3 text-gray-600">{app.role}</td>
              <td className="px-4 py-3">
                <StatusBadge status={app.status} />
              </td>
              <td className="px-4 py-3 text-gray-500">{app.location || "—"}</td>
              <td className="px-4 py-3 text-gray-500">
                {app.deadline ? format(new Date(app.deadline), "MMM d") : "—"}
              </td>
              <td className="px-4 py-3 text-gray-500">
                {app.fit_score !== null && app.fit_score !== undefined
                  ? `${Math.round(app.fit_score * 100)}%`
                  : "—"}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
