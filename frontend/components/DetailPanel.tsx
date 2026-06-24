"use client";
import { useState } from "react";
import { Application, Status, STATUS_LABELS } from "@/lib/api";
import {
  useUpdateApplication,
  useDeleteApplication,
  useGenerateCoverLetter,
  useGenerateAnswer,
} from "@/hooks/useApplications";
import { format } from "date-fns";
import { X } from "lucide-react";

interface Props {
  app: Application;
  onClose: () => void;
}

const STATUSES: Status[] = ["saved", "applied", "oa", "interview", "offer", "rejected"];

export function DetailPanel({ app, onClose }: Props) {
  const update = useUpdateApplication();
  const del = useDeleteApplication();
  const genCL = useGenerateCoverLetter();
  const genAns = useGenerateAnswer();

  const [editNotes, setEditNotes] = useState(app.notes || "");
  const [question, setQuestion] = useState("");
  const [generatedText, setGeneratedText] = useState("");
  const [generatedLabel, setGeneratedLabel] = useState("");

  async function setStatus(s: Status) {
    await update.mutateAsync({ id: app.id, data: { status: s } });
  }

  async function saveNotes() {
    await update.mutateAsync({ id: app.id, data: { notes: editNotes } });
  }

  async function deleteSelf() {
    if (!confirm("Delete this application?")) return;
    await del.mutateAsync(app.id);
    onClose();
  }

  async function coverLetter() {
    setGeneratedText("Generating…");
    setGeneratedLabel("Cover Letter");
    try {
      const text = await genCL.mutateAsync(app.id);
      setGeneratedText(text);
    } catch {
      setGeneratedText("Error — check that the backend LLM is configured.");
    }
  }

  async function answerQuestion() {
    if (!question.trim()) return;
    setGeneratedText("Generating…");
    setGeneratedLabel(`Answer: ${question}`);
    try {
      const text = await genAns.mutateAsync({ application_id: app.id, question });
      setGeneratedText(text);
    } catch {
      setGeneratedText("Error — check that the backend LLM is configured.");
    }
  }

  return (
    <div className="absolute inset-0 z-40 flex flex-col bg-surface overflow-hidden">
      {/* Header */}
      <div className="flex items-center justify-between px-4 py-3 border-b border-stroke shrink-0">
        <div className="min-w-0">
          <p className="text-sm font-semibold text-hi truncate">{app.company}</p>
          <p className="text-xs text-mid truncate">{app.role}</p>
        </div>
        <button onClick={onClose} className="text-lo hover:text-hi transition-colors shrink-0 ml-2">
          <X size={18} />
        </button>
      </div>

      <div className="flex-1 overflow-y-auto p-4 space-y-5">
        {/* Status */}
        <section>
          <p className="text-xs font-medium text-lo uppercase tracking-wide mb-2">Status</p>
          <div className="flex flex-wrap gap-1.5">
            {STATUSES.map((s) => (
              <button
                key={s}
                onClick={() => setStatus(s)}
                className={`px-3 py-1 rounded-full text-xs font-medium border transition-colors duration-150 ${
                  app.status === s
                    ? "bg-accent text-white border-accent"
                    : "text-mid border-stroke hover:border-accent"
                }`}
              >
                {STATUS_LABELS[s]}
              </button>
            ))}
          </div>
        </section>

        {/* Meta */}
        <section className="grid grid-cols-2 gap-3 text-sm">
          {app.location && <Info label="Location" value={app.location} />}
          {app.comp && <Info label="Compensation" value={app.comp} />}
          {app.source && <Info label="Source" value={app.source} />}
          {app.date_applied && (
            <Info label="Applied" value={format(new Date(app.date_applied), "MMM d, yyyy")} />
          )}
          {app.deadline && (
            <Info label="Deadline" value={format(new Date(app.deadline), "MMM d, yyyy")} />
          )}
          {app.fit_score !== null && app.fit_score !== undefined && (
            <Info label="Fit Score" value={`${Math.round(app.fit_score * 100)}%`} />
          )}
          {app.posting_url && (
            <div className="col-span-2">
              <p className="text-xs text-lo mb-0.5">Posting</p>
              <a
                href={app.posting_url}
                target="_blank"
                rel="noopener noreferrer"
                className="text-accent hover:underline break-all text-xs"
              >
                {app.posting_url}
              </a>
            </div>
          )}
        </section>

        {/* Job description */}
        {app.job_description && (
          <section>
            <p className="text-xs font-medium text-lo uppercase tracking-wide mb-1">Job Description</p>
            <p className="text-xs text-mid whitespace-pre-wrap leading-relaxed max-h-32 overflow-y-auto bg-card p-2 rounded-lg border border-stroke">
              {app.job_description}
            </p>
          </section>
        )}

        {/* Notes */}
        <section>
          <p className="text-xs font-medium text-lo uppercase tracking-wide mb-1">Notes</p>
          <textarea
            className="input h-20 resize-none text-xs"
            value={editNotes}
            onChange={(e) => setEditNotes(e.target.value)}
          />
          <button onClick={saveNotes} className="mt-1 text-xs text-accent hover:underline">
            Save notes
          </button>
        </section>

        {/* Generate */}
        <section className="space-y-2">
          <p className="text-xs font-medium text-lo uppercase tracking-wide">Generate</p>
          <button onClick={coverLetter} className="btn-primary text-xs w-full" disabled={genCL.isPending}>
            {genCL.isPending ? "Generating…" : "Cover Letter"}
          </button>
          <div className="flex gap-2">
            <input
              className="input flex-1 text-xs"
              placeholder="Ask an application question…"
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && answerQuestion()}
            />
            <button onClick={answerQuestion} className="btn-primary text-xs px-3" disabled={genAns.isPending}>
              →
            </button>
          </div>
        </section>

        {/* Generated output */}
        {generatedText && (
          <section>
            <p className="text-xs font-medium text-lo uppercase tracking-wide mb-1">{generatedLabel}</p>
            <div className="bg-card rounded-lg p-3 text-xs text-mid whitespace-pre-wrap leading-relaxed border border-stroke">
              {generatedText}
            </div>
            <button
              onClick={() => navigator.clipboard.writeText(generatedText)}
              className="mt-1 text-xs text-accent hover:underline"
            >
              Copy
            </button>
          </section>
        )}
      </div>

      {/* Footer */}
      <div className="px-4 py-3 border-t border-stroke shrink-0 flex justify-end">
        <button onClick={deleteSelf} className="btn-danger text-xs">
          Delete
        </button>
      </div>
    </div>
  );
}

function Info({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <p className="text-xs text-lo mb-0.5">{label}</p>
      <p className="text-xs font-medium text-hi">{value}</p>
    </div>
  );
}
