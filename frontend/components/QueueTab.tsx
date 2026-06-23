"use client";
import { useQueue } from "@/hooks/useApplications";
import { QueueCard } from "./QueueCard";

export function QueueTab() {
  const { data: items = [], isLoading } = useQueue();

  if (isLoading) {
    return <div className="text-center py-16 text-gray-400">Loading queue…</div>;
  }

  if (items.length === 0) {
    return (
      <div className="text-center py-16 text-gray-400">
        No applications queued. The scheduler will process new postings every 6 hours.
      </div>
    );
  }

  return (
    <div className="grid gap-4 max-w-3xl mx-auto">
      {items.map((item) => (
        <QueueCard key={item.id} item={item} />
      ))}
    </div>
  );
}
