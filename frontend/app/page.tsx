"use client";
import { useState } from "react";
import { useApplications, useQueue } from "@/hooks/useApplications";
import { Application, Status, Term } from "@/lib/api";
import { ApplicationList } from "@/components/ApplicationList";
import { FlowSankey } from "@/components/FlowSankey";
import { DetailPanel } from "@/components/DetailPanel";
import { AddApplicationModal } from "@/components/AddApplicationModal";
import { FilterBar } from "@/components/FilterBar";
import { ScrapeBar } from "@/components/ScrapeBar";
import { QueueTab } from "@/components/QueueTab";
import { Plus } from "lucide-react";

type View = "table" | "flow" | "queue";

function CrosshairIcon({ className }: { className?: string }) {
  return (
    <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" className={className}>
      <circle cx="8" cy="8" r="6.5" />
      <circle cx="8" cy="8" r="2.5" />
      <line x1="8" y1="1.5" x2="8" y2="5.5" />
      <line x1="8" y1="10.5" x2="8" y2="14.5" />
      <line x1="1.5" y1="8" x2="5.5" y2="8" />
      <line x1="10.5" y1="8" x2="14.5" y2="8" />
    </svg>
  );
}

export default function Home() {
  const [view, setView] = useState<View>("table");
  const [statusFilter, setStatusFilter] = useState<Status | "all">("all");
  const [companyFilter, setCompanyFilter] = useState("");
  const [termFilter, setTermFilter] = useState<Term | "all">("all");
  const [selected, setSelected] = useState<Application | null>(null);
  const [addOpen, setAddOpen] = useState(false);

  const { data: apps = [], isLoading } = useApplications(
    statusFilter === "all" ? undefined : statusFilter,
    companyFilter || undefined,
    termFilter === "all" ? undefined : termFilter
  );
  // Unfiltered — Sankey needs the full pipeline, not whatever the user has filtered
  const { data: allApps = [] } = useApplications();
  const { data: queue = [] } = useQueue();

  return (
    <div className="flex flex-col h-screen bg-surface overflow-hidden select-none">

      {/* ── Header ── */}
      <header className="flex items-center gap-2 px-3 pt-3 pb-2 shrink-0">
        {/* Brand */}
        <div className="flex items-center gap-1.5 mr-auto">
          <CrosshairIcon className="w-3.5 h-3.5 text-accent" />
          <span className="text-[11px] font-semibold tracking-widest uppercase text-mid">
            Tracker
          </span>
        </div>

        {/* Segmented nav */}
        <nav className="flex items-center bg-raised rounded-lg p-[3px] gap-[2px]">
          {(["table", "flow", "queue"] as View[]).map((v) => {
            const label = { table: "Table", flow: "Flow", queue: "Queue" }[v];
            const count = v === "table" ? apps.length : v === "queue" ? queue.length : null;
            return (
              <button
                key={v}
                onClick={() => setView(v)}
                className={`flex items-center gap-1 px-2.5 py-[5px] rounded-md text-[11px] font-medium transition-all duration-150 ${
                  view === v
                    ? "bg-card text-hi shadow-sm shadow-black/30"
                    : "text-lo hover:text-mid"
                }`}
              >
                {label}
                {count !== null && count > 0 && (
                  <span className={`text-[10px] tabular-nums ${view === v ? "text-mid" : "text-lo/60"}`}>
                    {count}
                  </span>
                )}
              </button>
            );
          })}
        </nav>

        {/* Add button */}
        <button
          onClick={() => setAddOpen(true)}
          className="w-6 h-6 flex items-center justify-center rounded-md bg-accent hover:bg-accent-d text-white transition-colors duration-150 shrink-0"
          title="Add application"
        >
          <Plus size={12} strokeWidth={2.5} />
        </button>
      </header>

      {/* ── Filters + scrape (hidden on Queue/Flow) ── */}
      {view === "table" && (
        <div className="px-3 pb-2 flex flex-col gap-1.5 shrink-0">
          <ScrapeBar />
          <FilterBar
            status={statusFilter}
            company={companyFilter}
            term={termFilter}
            onStatusChange={setStatusFilter}
            onCompanyChange={setCompanyFilter}
            onTermChange={setTermFilter}
          />
        </div>
      )}

      {/* ── Divider ── */}
      <div className="h-px bg-stroke mx-3 shrink-0" />

      {/* ── Content ── */}
      <main className="relative flex-1 overflow-y-auto">
        {view === "queue" ? (
          <QueueTab />
        ) : isLoading ? (
          <div className="flex items-center justify-center h-full gap-2 text-lo text-xs">
            <span className="w-1 h-1 rounded-full bg-lo animate-pulse" />
            Loading
          </div>
        ) : view === "table" ? (
          apps.length === 0 ? (
            <div className="flex flex-col items-center justify-center h-full gap-3 text-lo">
              <CrosshairIcon className="w-8 h-8 opacity-20" />
              <span className="text-xs">No applications match your filters</span>
            </div>
          ) : (
            <ApplicationList apps={apps} onSelect={setSelected} />
          )
        ) : (
          <FlowSankey apps={allApps} />
        )}

        {selected && <DetailPanel app={selected} onClose={() => setSelected(null)} />}
      </main>

      <AddApplicationModal open={addOpen} onClose={() => setAddOpen(false)} />
    </div>
  );
}
