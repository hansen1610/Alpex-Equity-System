"use client";

import { useEffect, useState } from "react";
import { api, type SettingField } from "../../lib/api";
import { ErrorBanner, Spinner } from "../../components/ui";

export default function SettingsPage() {
  const [fields, setFields] = useState<SettingField[] | null>(null);
  const [draft, setDraft] = useState<Record<string, string>>({});
  const [err, setErr] = useState<string | null>(null);
  const [saved, setSaved] = useState(false);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    api.getSettings()
      .then((res) => {
        setFields(res.fields);
        const d: Record<string, string> = {};
        for (const f of res.fields) d[f.key] = String(f.value);
        setDraft(d);
      })
      .catch((e) => setErr(String(e)));
  }, []);

  async function save() {
    setBusy(true);
    setErr(null);
    setSaved(false);
    // only send changed fields
    const changes: Record<string, string> = {};
    if (fields) {
      for (const f of fields) {
        if (draft[f.key] !== String(f.value)) changes[f.key] = draft[f.key];
      }
    }
    try {
      const res = await api.saveSettings(changes);
      setFields((prev) =>
        prev ? prev.map((f) => ({ ...f, value: res.fields.find((r) => r.key === f.key)?.value ?? f.value })) : prev,
      );
      setSaved(true);
    } catch (e) {
      setErr(String(e instanceof Error ? e.message : e));
    } finally {
      setBusy(false);
    }
  }

  const groups = fields
    ? Array.from(new Set(fields.map((f) => f.group)))
    : [];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-semibold">Settings</h1>
        <p className="text-sm text-slate-500">
          Customize risk, consensus, decision, and capital parameters. Values apply instantly to new
          decisions — no restart needed.
        </p>
      </div>

      {err && <ErrorBanner message={err} />}
      {saved && (
        <div className="rounded-lg border border-emerald-500/40 bg-emerald-500/10 px-4 py-2 text-sm text-emerald-300">
          Saved — new decisions will use these values.
        </div>
      )}

      {!fields ? (
        <Spinner label="Loading settings…" />
      ) : (
        <div className="space-y-6">
          {groups.map((group) => (
            <div key={group} className="rounded-xl border border-[var(--border)] bg-[var(--panel)] p-4">
              <h2 className="mb-3 font-mono text-sm font-bold uppercase tracking-widest text-on-surface">{group}</h2>
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                {fields.filter((f) => f.group === group).map((f) => (
                  <div key={f.key} className="flex flex-col gap-1">
                    <label className="text-sm text-slate-300">{f.label}</label>
                    {f.type === "bool" ? (
                      <button
                        onClick={() => setDraft({ ...draft, [f.key]: draft[f.key] === "true" ? "false" : "true" })}
                        className={`rounded-md border px-4 py-2 text-sm font-medium transition-colors ${
                          draft[f.key] === "true"
                            ? "border-emerald-500/40 bg-emerald-500/10 text-emerald-400"
                            : "border-outline-variant bg-surface text-slate-400"
                        }`}
                      >
                        {draft[f.key] === "true" ? "Enabled" : "Disabled"}
                      </button>
                    ) : (
                      <input
                        type="number"
                        value={draft[f.key] ?? ""}
                        min={f.min ?? undefined}
                        max={f.max ?? undefined}
                        step={f.type === "int" ? 1 : 0.1}
                        onChange={(e) => setDraft({ ...draft, [f.key]: e.target.value })}
                        className="rounded-md border border-[var(--border)] bg-[var(--panel-2)] px-3 py-2 font-mono text-sm tabular-nums text-slate-100 outline-none focus:border-sky-500"
                      />
                    )}
                    {f.min !== null && f.max !== null && (
                      <span className="text-[10px] text-slate-500">Range: {f.min} – {f.max}</span>
                    )}
                  </div>
                ))}
              </div>
            </div>
          ))}
          <button
            disabled={busy}
            onClick={save}
            className="rounded-md bg-sky-500 px-6 py-2 text-sm font-bold text-white shadow-[0_0_15px_rgba(14,165,233,0.3)] transition-colors hover:bg-sky-400 disabled:opacity-50"
          >
            {busy ? "Saving…" : "Save Settings"}
          </button>
        </div>
      )}
    </div>
  );
}
