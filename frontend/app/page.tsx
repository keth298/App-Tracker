"use client";
import { useState } from "react";
import { useApplications } from "@/hooks/useApplications";
import { Application, Status, Term } from "@/lib/api";
import { ApplicationList } from "@/components/ApplicationList";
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

  const views: View[] = ["table", "flow", "queue"];
  const viewLabel: Record<View, string> = { table: "Table", flow: "Flow", queue: "Queue" };

  return (
    <div className="flex flex-col h-screen bg-surface overflow-hidden">
      {/* Header */}
      <header className="flex items-center justify-between px-4 py-3 border-b border-stroke shrink-0">
        <span className="text-sm font-semibold text-hi tracking-tight">Internship Tracker</span>
        <button className="btn-primary text-xs px-3 py-1.5" onClick={() => setAddOpen(true)}>
          + Add
        </button>
      </header>

      {/* Tab bar */}
      <div className="flex px-4 py-2 gap-1 border-b border-stroke shrink-0">
        {views.map((v) => (
          <button
            key={v}
            onClick={() => setView(v)}
            className={`flex-1 py-1.5 text-xs font-medium rounded-md transition-colors duration-150 ${
              view === v ? "bg-accent text-white" : "text-mid hover:bg-raised"
            }`}
          >
            {viewLabel[v]}
          </button>
        ))}
      </div>

      {/* Filters + scrape (hidden on Queue view) */}
      {view !== "queue" && (
        <>
          <div className="px-4 py-2 border-b border-stroke shrink-0">
            <ScrapeBar />
          </div>
          <div className="px-4 py-2 border-b border-stroke shrink-0">
            <FilterBar
              status={statusFilter}
              company={companyFilter}
              term={termFilter}
              onStatusChange={setStatusFilter}
              onCompanyChange={setCompanyFilter}
              onTermChange={setTermFilter}
            />
          </div>
        </>
      )}

      {/* Content */}
      <main className="relative flex-1 overflow-y-auto">
        {view === "queue" ? (
          <QueueTab />
        ) : isLoading ? (
          <div className="flex items-center justify-center h-full text-lo text-sm">
            Loading…
          </div>
        ) : view === "table" ? (
          <ApplicationList apps={apps} onSelect={setSelected} />
        ) : (
          <FlowSankey apps={apps} />
        )}
        {selected && <DetailPanel app={selected} onClose={() => setSelected(null)} />}
      </main>
      <AddApplicationModal open={addOpen} onClose={() => setAddOpen(false)} />
    </div>
  );
}
