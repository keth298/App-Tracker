"use client";
import { useState } from "react";
import { useCreateApplication } from "@/hooks/useApplications";
import { ApplicationCreate, Status, Term, TERMS } from "@/lib/api";

interface Props {
  open: boolean;
  onClose: () => void;
}

const STATUSES: Status[] = ["saved", "applied", "oa", "interview", "offer", "rejected"];

export function AddApplicationModal({ open, onClose }: Props) {
  const create = useCreateApplication();
  const [form, setForm] = useState<ApplicationCreate>({
    company: "",
    role: "",
    status: "saved",
    term: "Summer 2027",
  });

  if (!open) return null;

  function set(k: keyof ApplicationCreate, v: string) {
    setForm((f) => ({ ...f, [k]: v }));
  }

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    if (!form.company || !form.role) return;
    await create.mutateAsync(form);
    setForm({ company: "", role: "", status: "saved", term: "Summer 2027" });
    onClose();
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40">
      <div className="bg-white rounded-xl shadow-xl w-full max-w-md p-6 space-y-4">
        <h2 className="text-lg font-semibold">Add Application</h2>
        <form onSubmit={submit} className="space-y-3">
          <Field label="Company *">
            <input
              className="input"
              value={form.company}
              onChange={(e) => set("company", e.target.value)}
              required
            />
          </Field>
          <Field label="Role *">
            <input
              className="input"
              value={form.role}
              onChange={(e) => set("role", e.target.value)}
              required
            />
          </Field>
          <Field label="Status">
            <select className="input" value={form.status} onChange={(e) => set("status", e.target.value)}>
              {STATUSES.map((s) => (
                <option key={s} value={s}>
                  {s.charAt(0).toUpperCase() + s.slice(1)}
                </option>
              ))}
            </select>
          </Field>
          <Field label="Term">
            <select
              className="input"
              value={form.term}
              onChange={(e) => set("term", e.target.value)}
            >
              {TERMS.map((t) => (
                <option key={t} value={t}>
                  {t}
                </option>
              ))}
            </select>
          </Field>
          <Field label="Posting URL">
            <input
              className="input"
              type="url"
              value={form.posting_url || ""}
              onChange={(e) => set("posting_url", e.target.value)}
            />
          </Field>
          <Field label="Location">
            <input
              className="input"
              value={form.location || ""}
              onChange={(e) => set("location", e.target.value)}
            />
          </Field>
          <Field label="Compensation">
            <input
              className="input"
              value={form.comp || ""}
              onChange={(e) => set("comp", e.target.value)}
            />
          </Field>
          <Field label="Deadline">
            <input
              className="input"
              type="date"
              value={form.deadline || ""}
              onChange={(e) => set("deadline", e.target.value)}
            />
          </Field>
          <Field label="Notes">
            <textarea
              className="input h-20 resize-none"
              value={form.notes || ""}
              onChange={(e) => set("notes", e.target.value)}
            />
          </Field>
          <div className="flex gap-2 justify-end pt-2">
            <button type="button" className="btn-ghost" onClick={onClose}>
              Cancel
            </button>
            <button type="submit" className="btn-primary" disabled={create.isPending}>
              {create.isPending ? "Saving..." : "Save"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}

function Field({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div>
      <label className="block text-sm font-medium text-gray-700 mb-1">{label}</label>
      {children}
    </div>
  );
}
