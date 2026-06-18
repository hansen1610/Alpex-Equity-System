"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";

export function SymbolSearch() {
  const router = useRouter();
  const [q, setQ] = useState("");
  return (
    <form
      onSubmit={(e) => {
        e.preventDefault();
        const sym = q.trim().toUpperCase();
        if (sym) router.push(`/stock/${sym}`);
      }}
      className="relative"
    >
      <input
        value={q}
        onChange={(e) => setQ(e.target.value)}
        placeholder="Search symbol e.g. BBCA"
        className="w-full rounded-md border border-[var(--border)] bg-[var(--panel)] px-3 py-1.5 text-sm outline-none placeholder:text-slate-500 focus:border-sky-500"
      />
    </form>
  );
}
