"use client";
import { useState } from "react";
import { QueueItem } from "@/lib/api";
import { useMarkApplied, useSetGradYear } from "@/hooks/useApplications";
import { ExternalLink, Download, Check } from "lucide-react";

interface Props {
  item: QueueItem;
}

function AtsBadge({ score }: { score?: number }) {
  if (score === undefined || score === null) return null;
  const color =
    score >= 85 ? "bg-ok/20 text-ok" : score >= 70 ? "bg-warn/20 text-warn" : "bg-bad/20 text-bad";
  return (
    <span className={`text-xs font-semibold px-2 py-0.5 rounded-full ${color} shrink-0`}>
      ATS {score}
    </span>
  );
}

export function QueueCard({ item }: Props) {
  const [copied, setCopied] = useState(false);
  const [activeYear, setActiveYear] = useState<2028 | 2029>(
    (item.grad_year as 2028 | 2029) ?? 2028
  );
  const markApplied = useMarkApplied();
  const setGradYear = useSetGradYear();

  const gaps: string[] = (() => {
    try { return item.ats_gaps ? JSON.parse(item.ats_gaps) : []; } catch { return []; }
  })();

  // Always generate the URL — backend falls back to base PDF if no tailored resume
  const resumeUrl = `http://localhost:8000/applications/${item.id}/resume?grad_year=${activeYear}`;

  function handleCopy() {
    if (!item.cover_letter) return;
    navigator.clipboard.writeText(item.cover_letter).then(() => {
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    });
  }

  function handleYearToggle(year: 2028 | 2029) {
    setActiveYear(year);
    setGradYear.mutate({ id: item.id, grad_year: year });
  }

  function handleOpenAutofill() {
    const write = item.cover_letter
      ? navigator.clipboard.writeText(item.cover_letter)
      : Promise.resolve();
    write.catch(() => {}).finally(() => {
      if (item.posting_url) window.open(item.posting_url, "_blank");
    });
  }

  return (
    <div className="bg-card border border-stroke rounded-xl p-4 flex flex-col gap-3">
      {/* Header */}
      <div className="flex items-start justify-between gap-2">
        <div className="min-w-0">
          <p className="text-sm font-semibold text-hi truncate">
            {item.company}
            <span className="font-normal text-mid"> · {item.role}</span>
          </p>
          <div className="flex items-center gap-1.5 mt-0.5">
            {item.location && (
              <span className="text-xs text-lo">{item.location}</span>
            )}
            {item.location && item.posting_url && <span className="text-lo text-xs">·</span>}
            {item.posting_url && (
              <a
                href={item.posting_url}
                target="_blank"
                rel="noreferrer"
                className="text-xs text-accent hover:underline truncate max-w-[180px]"
              >
                {(() => { try { return new URL(item.posting_url).hostname; } catch { return item.posting_url; } })()}
              </a>
            )}
          </div>
        </div>
        <AtsBadge score={item.ats_score} />
      </div>

      {/* Gaps */}
      {gaps.length > 0 && (
        <div className="flex flex-wrap gap-1">
          {gaps.map((g) => (
            <span key={g} className="text-xs bg-raised text-lo px-2 py-0.5 rounded-full border border-stroke">
              {g}
            </span>
          ))}
        </div>
      )}

      {/* Cover letter */}
      {item.cover_letter && (
        <div className="flex flex-col gap-1">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-lo">Cover Letter</span>
            <button onClick={handleCopy} className="text-xs text-accent hover:underline">
              {copied ? "Copied!" : "Copy"}
            </button>
          </div>
          <textarea
            readOnly
            value={item.cover_letter}
            rows={5}
            className="w-full text-xs text-mid border border-stroke rounded-lg p-2 bg-surface resize-none focus:outline-none leading-relaxed"
          />
        </div>
      )}

      {/* Grad year + actions */}
      <div className="flex items-center justify-between gap-2">
        {/* Year toggle */}
        <div className="flex items-center gap-2">
          <span className="text-xs text-lo">Grad:</span>
          <div className="flex rounded-lg border border-stroke overflow-hidden">
            {([2028, 2029] as const).map((y) => (
              <button
                key={y}
                onClick={() => handleYearToggle(y)}
                className={`px-2.5 py-1 text-xs font-medium transition-colors duration-150 ${
                  activeYear === y ? "bg-accent text-white" : "text-mid hover:bg-raised"
                }`}
              >
                {y}
              </button>
            ))}
          </div>
        </div>

        {/* Action buttons */}
        <div className="flex gap-1.5">
          <a
            href={resumeUrl}
            download
            className="inline-flex items-center gap-1 text-xs px-2.5 py-1.5 rounded-lg border border-stroke text-mid hover:bg-raised transition-colors duration-150"
          >
            <Download size={12} />
            Resume
          </a>
          <button
            onClick={handleOpenAutofill}
            className="inline-flex items-center gap-1 text-xs px-2.5 py-1.5 rounded-lg border border-accent/40 text-accent hover:bg-accent/10 transition-colors duration-150"
          >
            <ExternalLink size={12} />
            Open
          </button>
          <button
            onClick={() => markApplied.mutate(item.id)}
            disabled={markApplied.isPending}
            className="inline-flex items-center gap-1 text-xs px-2.5 py-1.5 rounded-lg bg-accent text-white hover:bg-accent-d transition-colors duration-150 disabled:opacity-50"
          >
            <Check size={12} />
            {markApplied.isPending ? "…" : "Done"}
          </button>
        </div>
      </div>
    </div>
  );
}
