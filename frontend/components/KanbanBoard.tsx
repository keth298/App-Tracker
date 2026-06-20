"use client";
import { Application, Status, STATUS_LABELS, STATUS_COLORS } from "@/lib/api";
import { StatusBadge } from "./StatusBadge";
import { useUpdateApplication } from "@/hooks/useApplications";
import { cn } from "@/lib/utils";

const COLUMNS: Status[] = ["saved", "applied", "oa", "interview", "offer", "rejected"];

interface Props {
  apps: Application[];
  onSelect: (app: Application) => void;
}

export function KanbanBoard({ apps, onSelect }: Props) {
  const update = useUpdateApplication();

  function byStatus(s: Status) {
    return apps.filter((a) => a.status === s);
  }

  function handleDrop(e: React.DragEvent, status: Status) {
    const id = parseInt(e.dataTransfer.getData("application_id"));
    if (!isNaN(id)) {
      update.mutate({ id, data: { status } });
    }
  }

  function handleDragStart(e: React.DragEvent, app: Application) {
    e.dataTransfer.setData("application_id", String(app.id));
  }

  return (
    <div className="flex gap-3 overflow-x-auto pb-4">
      {COLUMNS.map((status) => {
        const col = byStatus(status);
        return (
          <div
            key={status}
            className="flex-shrink-0 w-52 flex flex-col"
            onDragOver={(e) => e.preventDefault()}
            onDrop={(e) => handleDrop(e, status)}
          >
            <div className="flex items-center justify-between mb-2">
              <span className="text-xs font-semibold text-gray-600 uppercase tracking-wide">
                {STATUS_LABELS[status]}
              </span>
              <span className="text-xs text-gray-400 bg-gray-100 rounded-full px-2 py-0.5">
                {col.length}
              </span>
            </div>
            <div className="flex-1 space-y-2 min-h-20 rounded-xl bg-gray-50 p-2 border border-gray-200">
              {col.map((app) => (
                <div
                  key={app.id}
                  draggable
                  onDragStart={(e) => handleDragStart(e, app)}
                  onClick={() => onSelect(app)}
                  className="bg-white rounded-lg p-2.5 shadow-sm border border-gray-100 cursor-pointer hover:border-blue-300 transition-colors"
                >
                  <p className="font-medium text-sm text-gray-900 truncate">{app.company}</p>
                  <p className="text-xs text-gray-500 truncate mt-0.5">{app.role}</p>
                  {app.fit_score !== null && app.fit_score !== undefined && (
                    <div className="mt-1.5">
                      <div className="h-1 rounded-full bg-gray-100">
                        <div
                          className="h-1 rounded-full bg-blue-500"
                          style={{ width: `${Math.round(app.fit_score * 100)}%` }}
                        />
                      </div>
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        );
      })}
    </div>
  );
}
