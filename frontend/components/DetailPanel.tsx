"use client";
import { useState } from "react";
import { Application, Status, STATUS_LABELS } from "@/lib/api";
import { StatusBadge } from "./StatusBadge";
import { useUpdateApplication, useDeleteApplication, useGenerateCoverLetter, useGenerateAnswer } from "@/hooks/useApplications";
import { format } from "date-fns";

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
    setGeneratedText("Generating...");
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
    setGeneratedText("Generating...");
    setGeneratedLabel(`Answer: ${question}`);
    try {
      const text = await genAns.mutateAsync({ application_id: app.id, question });
      setGeneratedText(text);
    } catch {
      setGeneratedText("Error — check that the backend LLM is configured.");
    }
  }

  return (
    <div className="fixed inset-y-0 right-0 z-40 w-full max-w-lg bg-white shadow-xl flex flex-col overflow-hidden border-l border-gray-200">
      <div className="flex items-center justify-between p-4 border-b">
        <div>
          <h2 className="font-semibold text-lg">{app.company}</h2>
          <p className="text-sm text-gray-500">{app.role}</p>
        </div>
        <button onClick={onClose} className="text-gray-400 hover:text-gray-600 text-xl font-bold">
          ×
        </button>
      </div>

      <div className="flex-1 overflow-y-auto p-4 space-y-5">
        <section>
          <p className="text-xs font-medium text-gray-500 uppercase tracking-wide mb-2">Status</p>
          <div className="flex flex-wrap gap-2">
            {STATUSES.map((s) => (
              <button
                key={s}
                onClick={() => setStatus(s)}
                className={`px-3 py-1 rounded-full text-xs font-medium border transition-colors ${
                  app.status === s
                    ? "bg-blue-600 text-white border-blue-600"
                    : "bg-white text-gray-600 border-gray-300 hover:border-blue-400"
                }`}
              >
                {STATUS_LABELS[s]}
              </button>
            ))}
          </div>
        </section>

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
              <p className="text-xs text-gray-400 mb-0.5">Posting</p>
              <a
                href={app.posting_url}
                target="_blank"
                rel="noopener noreferrer"
                className="text-blue-600 hover:underline break-all text-xs"
              >
                {app.posting_url}
              </a>
            </div>
          )}
        </section>

        {app.job_description && (
          <section>
            <p className="text-xs font-medium text-gray-500 uppercase tracking-wide mb-1">Job Description</p>
            <p className="text-sm text-gray-700 whitespace-pre-wrap leading-relaxed max-h-40 overflow-y-auto bg-gray-50 p-2 rounded">
              {app.job_description}
            </p>
          </section>
        )}

        <section>
          <p className="text-xs font-medium text-gray-500 uppercase tracking-wide mb-1">Notes</p>
          <textarea
            className="w-full border border-gray-200 rounded-lg p-2 text-sm h-24 resize-none focus:outline-none focus:ring-2 focus:ring-blue-500"
            value={editNotes}
            onChange={(e) => setEditNotes(e.target.value)}
          />
          <button onClick={saveNotes} className="mt-1 text-xs text-blue-600 hover:underline">
            Save notes
          </button>
        </section>

        <section className="space-y-2">
          <p className="text-xs font-medium text-gray-500 uppercase tracking-wide">Generate</p>
          <button onClick={coverLetter} className="btn-primary text-sm w-full" disabled={genCL.isPending}>
            {genCL.isPending ? "Generating..." : "Cover Letter"}
          </button>
          <div className="flex gap-2">
            <input
              className="input flex-1 text-sm"
              placeholder="Ask an application question..."
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && answerQuestion()}
            />
            <button onClick={answerQuestion} className="btn-primary text-sm px-3" disabled={genAns.isPending}>
              →
            </button>
          </div>
        </section>

        {generatedText && (
          <section>
            <p className="text-xs font-medium text-gray-500 uppercase tracking-wide mb-1">
              {generatedLabel}
            </p>
            <div className="bg-gray-50 rounded-lg p-3 text-sm whitespace-pre-wrap leading-relaxed border border-gray-100">
              {generatedText}
            </div>
            <button
              onClick={() => navigator.clipboard.writeText(generatedText)}
              className="mt-1 text-xs text-blue-600 hover:underline"
            >
              Copy to clipboard
            </button>
          </section>
        )}
      </div>

      <div className="p-4 border-t flex justify-end">
        <button onClick={deleteSelf} className="text-red-500 text-sm hover:underline">
          Delete application
        </button>
      </div>
    </div>
  );
}

function Info({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <p className="text-xs text-gray-400 mb-0.5">{label}</p>
      <p className="text-sm font-medium text-gray-800">{value}</p>
    </div>
  );
}
