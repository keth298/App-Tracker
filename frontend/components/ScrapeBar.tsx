"use client";
import { useState } from "react";
import { useScrapePosting } from "@/hooks/useApplications";

export function ScrapeBar() {
  const [url, setUrl] = useState("");
  const scrape = useScrapePosting();

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    if (!url.trim()) return;
    const result = await scrape.mutateAsync(url.trim());
    if (result.status === "saved") {
      setUrl("");
    } else if (result.status === "exists") {
      alert("Already tracked.");
    } else if (result.error) {
      alert(result.error);
    }
  }

  return (
    <form onSubmit={submit} className="flex gap-2">
      <input
        className="input flex-1 text-xs py-1.5"
        type="url"
        placeholder="Paste Greenhouse, Lever, or Ashby URL…"
        value={url}
        onChange={(e) => setUrl(e.target.value)}
      />
      <button type="submit" className="btn-primary text-xs px-3 py-1.5 shrink-0" disabled={scrape.isPending}>
        {scrape.isPending ? "…" : "Save"}
      </button>
    </form>
  );
}
