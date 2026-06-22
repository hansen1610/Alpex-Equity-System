"use client";

import { useLocale } from "../lib/i18n";

export function LangToggle() {
  const { locale, toggle } = useLocale();
  return (
    <button
      onClick={toggle}
      className="flex items-center gap-1 rounded-md border border-[var(--border)] bg-[var(--panel)] px-2 py-1 text-xs font-mono font-bold transition-colors hover:border-sky-500"
      title="Switch language"
    >
      <span className={locale === "id" ? "text-sky-400" : "text-slate-500"}>ID</span>
      <span className="text-slate-600">|</span>
      <span className={locale === "en" ? "text-sky-400" : "text-slate-500"}>EN</span>
    </button>
  );
}
