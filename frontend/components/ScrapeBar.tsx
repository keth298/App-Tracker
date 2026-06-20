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
      alert("This posting is already tracked.");
    } else if (result.error) {
      alert(result.error);
    }
  }

  return (
    <form onSubmit={submit} className="flex gap-2">
      <input
        className="input flex-1 text-sm"
        type="url"
        placeholder="Paste a Greenhouse, Lever, or Ashby posting URL..."
        value={url}
        onChange={(e) => setUrl(e.target.value)}
      />
      <button type="submit" className="btn-primary text-sm" disabled={scrape.isPending}>
        {scrape.isPending ? "Scraping..." : "Save Posting"}
      </button>
    </form>
  );
}
