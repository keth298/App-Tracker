"use client";
import { useState } from "react";
import { useApplications } from "@/hooks/useApplications";
import { Application, Status, Term } from "@/lib/api";
import { ApplicationTable } from "@/components/ApplicationTable";
import { FlowSankey } from "@/components/FlowSankey";
import { DetailPanel } from "@/components/DetailPanel";
import { AddApplicationModal } from "@/components/AddApplicationModal";
import { FilterBar } from "@/components/FilterBar";
import { ScrapeBar } from "@/components/ScrapeBar";
import { QueueTab } from "@/components/QueueTab";

type View = "table" | "flow" | "queue";

export default function Home() {
  const [view, setView] = useState<View>("table");
  const [statusFilter, setStatusFilter] = useState<Status | "all">("all");
  const [companyFilter, setCompanyFilter] = useState("");
  const [termFilter, setTermFilter] = useState<Term | "all">("Summer 2027");
  const [selected, setSelected] = useState<Application | null>(null);
  const [addOpen, setAddOpen] = useState(false);

  const { data: apps = [], isLoading } = useApplications(
    statusFilter === "all" ? undefined : statusFilter,
    companyFilter || undefined,
    termFilter === "all" ? undefined : termFilter
  );

  return (
    <div className="min-h-screen flex flex-col">
      <header className="bg-white border-b border-gray-200 px-6 py-4">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-xl font-bold text-gray-900">Internship Tracker</h1>
            <p className="text-xs text-gray-400 mt-0.5">
              {apps.length} applications · {termFilter}
            </p>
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
                onClick={() => setView("flow")}
                className={`px-3 py-1.5 text-xs font-medium ${view === "flow" ? "bg-blue-600 text-white" : "text-gray-600 hover:bg-gray-50"}`}
              >
                Flow
              </button>
              <button
                onClick={() => setView("queue")}
                className={`px-3 py-1.5 text-xs font-medium ${view === "queue" ? "bg-blue-600 text-white" : "text-gray-600 hover:bg-gray-50"}`}
              >
                Queue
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
          term={termFilter}
          onStatusChange={setStatusFilter}
          onCompanyChange={setCompanyFilter}
          onTermChange={setTermFilter}
        />
      </div>

      <main className="flex-1 p-6">
        {view === "queue" ? (
          <QueueTab />
        ) : isLoading ? (
          <div className="text-center py-16 text-gray-400">Loading...</div>
        ) : view === "table" ? (
          <ApplicationTable apps={apps} onSelect={setSelected} />
        ) : (
          <FlowSankey apps={apps} />
        )}
      </main>

      {selected && <DetailPanel app={selected} onClose={() => setSelected(null)} />}

      <AddApplicationModal open={addOpen} onClose={() => setAddOpen(false)} />
    </div>
  );
}
