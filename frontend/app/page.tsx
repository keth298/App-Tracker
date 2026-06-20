"use client";
import { useState } from "react";
import { useApplications } from "@/hooks/useApplications";
import { Application, Status } from "@/lib/api";
import { ApplicationTable } from "@/components/ApplicationTable";
import { KanbanBoard } from "@/components/KanbanBoard";
import { DetailPanel } from "@/components/DetailPanel";
import { AddApplicationModal } from "@/components/AddApplicationModal";
import { FilterBar } from "@/components/FilterBar";
import { ScrapeBar } from "@/components/ScrapeBar";

type View = "table" | "kanban";

export default function Home() {
  const [view, setView] = useState<View>("table");
  const [statusFilter, setStatusFilter] = useState<Status | "all">("all");
  const [companyFilter, setCompanyFilter] = useState("");
  const [selected, setSelected] = useState<Application | null>(null);
  const [addOpen, setAddOpen] = useState(false);

  const { data: apps = [], isLoading } = useApplications(
    statusFilter === "all" ? undefined : statusFilter,
    companyFilter || undefined
  );

  return (
    <div className="min-h-screen flex flex-col">
      <header className="bg-white border-b border-gray-200 px-6 py-4">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-xl font-bold text-gray-900">Internship Tracker</h1>
            <p className="text-xs text-gray-400 mt-0.5">{apps.length} applications</p>
          </div>
          <div className="flex items-center gap-2">
            <div className="flex rounded-lg border border-gray-200 overflow-hidden">
              <button
                onClick={() => setView("table")}
                className={`px-3 py-1.5 text-xs font-medium ${view === "table" ? "bg-blue-600 text-white" : "text-gray-600 hover:bg-gray-50"}`}
              >
                Table
              </button>
              <button
                onClick={() => setView("kanban")}
                className={`px-3 py-1.5 text-xs font-medium ${view === "kanban" ? "bg-blue-600 text-white" : "text-gray-600 hover:bg-gray-50"}`}
              >
                Kanban
              </button>
            </div>
            <button className="btn-primary text-sm" onClick={() => setAddOpen(true)}>
              + Add
            </button>
          </div>
        </div>
      </header>

      <div className="px-6 py-3 bg-white border-b border-gray-100">
        <ScrapeBar />
      </div>

      <div className="px-6 py-3 border-b border-gray-100 bg-white">
        <FilterBar
          status={statusFilter}
          company={companyFilter}
          onStatusChange={setStatusFilter}
          onCompanyChange={setCompanyFilter}
        />
      </div>

      <main className="flex-1 p-6">
        {isLoading ? (
          <div className="text-center py-16 text-gray-400">Loading...</div>
        ) : view === "table" ? (
          <ApplicationTable apps={apps} onSelect={setSelected} />
        ) : (
          <KanbanBoard apps={apps} onSelect={setSelected} />
        )}
      </main>

      {selected && (
        <DetailPanel
          app={selected}
          onClose={() => setSelected(null)}
        />
      )}

      <AddApplicationModal open={addOpen} onClose={() => setAddOpen(false)} />
    </div>
  );
}
