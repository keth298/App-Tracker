"use client";
import { useState } from "react";
import { QueueItem } from "@/lib/api";
import { useMarkApplied } from "@/hooks/useApplications";

interface Props {
  item: QueueItem;
}

function AtsBadge({ score }: { score?: number }) {
  if (score === undefined || score === null) return null;
  const color =
    score >= 85
      ? "bg-green-100 text-green-700"
      : score >= 70
      ? "bg-yellow-100 text-yellow-700"
      : "bg-red-100 text-red-700";
  return (
    <span className={`text-xs font-semibold px-2 py-0.5 rounded-full ${color}`}>
      ATS {score}
    </span>
  );
}

export function QueueCard({ item }: Props) {
  const [copied, setCopied] = useState(false);
  const markApplied = useMarkApplied();

  const gaps: string[] = (() => {
    try {
      return item.ats_gaps ? JSON.parse(item.ats_gaps) : [];
    } catch {
      return [];
    }
  })();

  const resumeUrl = `http://localhost:8000/applications/${item.id}/resume`;

  function handleCopy() {
    if (!item.cover_letter) return;
    navigator.clipboard.writeText(item.cover_letter).then(() => {
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    });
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
    <div className="bg-white border border-gray-200 rounded-xl p-5 flex flex-col gap-4">
      <div className="flex items-start justify-between gap-2">
        <div>
          <p className="font-semibold text-gray-900 text-sm">
            {item.role}{" "}
            <span className="font-normal text-gray-500">· {item.company}</span>
            {item.location && (
              <span className="font-normal text-gray-400"> · {item.location}</span>
            )}
          </p>
          {item.posting_url && (
            <a
              href={item.posting_url}
              target="_blank"
              rel="noreferrer"
              className="text-xs text-blue-500 hover:underline truncate block max-w-xs mt-0.5"
            >
              {item.posting_url}
            </a>
          )}
        </div>
        <AtsBadge score={item.ats_score} />
      </div>

      {gaps.length > 0 && (
        <div className="flex flex-wrap gap-1">
          {gaps.map((g) => (
            <span key={g} className="text-xs bg-gray-100 text-gray-500 px-2 py-0.5 rounded-full">
              {g}
            </span>
          ))}
        </div>
      )}

      {item.cover_letter && (
        <div className="flex flex-col gap-1">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-gray-500">Cover Letter</span>
            <button
              onClick={handleCopy}
              className="text-xs text-blue-500 hover:text-blue-700"
            >
              {copied ? "Copied!" : "Copy"}
            </button>
          </div>
          <textarea
            readOnly
            value={item.cover_letter}
            rows={6}
            className="w-full text-xs text-gray-700 border border-gray-200 rounded-lg p-2 bg-gray-50 resize-none focus:outline-none"
          />
        </div>
      )}

      <div className="flex flex-wrap gap-2">
        {item.tailored_resume_path && (
          <a
            href={resumeUrl}
            download
            className="text-xs px-3 py-1.5 rounded-lg border border-gray-200 text-gray-700 hover:bg-gray-50 font-medium"
          >
            Download Resume
          </a>
        )}
        <button
          onClick={handleOpenAutofill}
          className="text-xs px-3 py-1.5 rounded-lg border border-blue-200 text-blue-600 hover:bg-blue-50 font-medium"
        >
          Open &amp; Autofill
        </button>
        <button
          onClick={() => markApplied.mutate(item.id)}
          disabled={markApplied.isPending}
          className="text-xs px-3 py-1.5 rounded-lg bg-blue-600 text-white hover:bg-blue-700 font-medium disabled:opacity-50"
        >
          {markApplied.isPending ? "Marking…" : "Mark Applied"}
        </button>
      </div>
    </div>
  );
}
