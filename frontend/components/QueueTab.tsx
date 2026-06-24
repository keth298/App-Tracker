"use client";
import { useQueue } from "@/hooks/useApplications";
import { QueueCard } from "./QueueCard";

export function QueueTab() {
  const { data: items = [], isLoading } = useQueue();

  if (isLoading) {
    return (
      <div className="flex items-center justify-center py-20 text-lo text-sm">
        Loading queue…
      </div>
    );
  }

  if (items.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center py-20 text-lo text-sm text-center px-6">
        <p>No applications queued.</p>
        <p className="text-xs mt-1">The scheduler processes new postings every 6 hours.</p>
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-3 p-4">
      {items.map((item) => (
        <QueueCard key={item.id} item={item} />
      ))}
    </div>
  );
}
