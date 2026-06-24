"use client";
import { Application } from "@/lib/api";
import { StatusBadge } from "./StatusBadge";
import { format } from "date-fns";

interface Props {
  apps: Application[];
  onSelect: (app: Application) => void;
}

export function ApplicationList({ apps, onSelect }: Props) {
  if (apps.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center py-20 text-lo text-sm">
        No applications. Add one or scrape a posting.
      </div>
    );
  }

  return (
    <div className="flex flex-col divide-y divide-stroke overflow-y-auto">
      {apps.map((app) => (
        <button
          key={app.id}
          onClick={() => onSelect(app)}
          className="flex flex-col items-start px-4 py-3 hover:bg-raised transition-colors duration-150 text-left w-full"
        >
          <div className="flex items-center gap-1.5 w-full min-w-0">
            <span className="text-sm font-medium text-hi truncate">{app.company}</span>
            <span className="text-lo text-xs shrink-0">·</span>
            <span className="text-sm text-mid truncate">{app.role}</span>
          </div>
          <div className="flex items-center gap-2 mt-1 w-full">
            <StatusBadge status={app.status} />
            {app.location && (
              <span className="text-xs text-lo truncate">{app.location}</span>
            )}
            <span className="text-xs text-lo ml-auto shrink-0">
              {format(new Date(app.date_saved), "MMM d")}
            </span>
          </div>
        </button>
      ))}
    </div>
  );
}
