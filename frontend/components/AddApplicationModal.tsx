"use client";
import { useState, useEffect } from "react";
import { useCreateApplication } from "@/hooks/useApplications";
import { ApplicationCreate, Status, Term, TERMS } from "@/lib/api";
import { X } from "lucide-react";

interface Props {
  open: boolean;
  onClose: () => void;
}

const STATUSES: Status[] = ["saved", "applied", "oa", "interview", "offer", "rejected"];

function Field({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div>
      <label className="block text-xs font-medium text-mid mb-1">{label}</label>
      {children}
    </div>
  );
}

export function AddApplicationModal({ open, onClose }: Props) {
  const create = useCreateApplication();
  const [visible, setVisible] = useState(false);
  const [form, setForm] = useState<ApplicationCreate>({
    company: "",
    role: "",
    status: "saved",
    term: "Summer 2027",
  });

  // Animate in/out
  useEffect(() => {
    if (open) {
      // Defer to next frame so CSS transition fires
      requestAnimationFrame(() => setVisible(true));
    } else {
      setVisible(false);
    }
  }, [open]);

  if (!open && !visible) return null;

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
    <div
      className={`absolute inset-0 z-50 flex flex-col justify-end transition-colors duration-200 ${
        visible ? "bg-black/60" : "bg-transparent"
      }`}
      onClick={(e) => e.target === e.currentTarget && onClose()}
    >
      <div
        className={`bg-card border-t border-stroke rounded-t-2xl w-full max-h-[90%] overflow-y-auto transition-transform duration-200 ease-out ${
          visible ? "translate-y-0" : "translate-y-full"
        }`}
      >
        {/* Handle */}
        <div className="flex justify-center pt-3 pb-1">
          <div className="w-10 h-1 rounded-full bg-stroke" />
        </div>

        <div className="px-4 pb-4">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-sm font-semibold text-hi">Add Application</h2>
            <button onClick={onClose} className="text-lo hover:text-hi transition-colors">
              <X size={18} />
            </button>
          </div>

          <form onSubmit={submit} className="space-y-3">
            <Field label="Company *">
              <input className="input text-sm" value={form.company} onChange={(e) => set("company", e.target.value)} required />
            </Field>
            <Field label="Role *">
              <input className="input text-sm" value={form.role} onChange={(e) => set("role", e.target.value)} required />
            </Field>
            <Field label="Status">
              <select className="input text-sm" value={form.status} onChange={(e) => set("status", e.target.value)}>
                {STATUSES.map((s) => (
                  <option key={s} value={s}>{s.charAt(0).toUpperCase() + s.slice(1)}</option>
                ))}
              </select>
            </Field>
            <Field label="Term">
              <select className="input text-sm" value={form.term} onChange={(e) => set("term", e.target.value)}>
                {TERMS.map((t) => <option key={t} value={t}>{t}</option>)}
              </select>
            </Field>
            <Field label="Posting URL">
              <input className="input text-sm" type="url" value={form.posting_url || ""} onChange={(e) => set("posting_url", e.target.value)} />
            </Field>
            <Field label="Location">
              <input className="input text-sm" value={form.location || ""} onChange={(e) => set("location", e.target.value)} />
            </Field>
            <Field label="Compensation">
              <input className="input text-sm" value={form.comp || ""} onChange={(e) => set("comp", e.target.value)} />
            </Field>
            <Field label="Deadline">
              <input className="input text-sm" type="date" value={form.deadline || ""} onChange={(e) => set("deadline", e.target.value)} />
            </Field>
            <Field label="Notes">
              <textarea className="input h-20 resize-none text-sm" value={form.notes || ""} onChange={(e) => set("notes", e.target.value)} />
            </Field>
            <div className="flex gap-2 pt-1">
              <button type="button" className="btn-ghost flex-1" onClick={onClose}>Cancel</button>
              <button type="submit" className="btn-primary flex-1" disabled={create.isPending}>
                {create.isPending ? "Saving…" : "Save"}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
}
