import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import Link from "next/link";
import "./globals.css";
import { SymbolSearch } from "../components/SymbolSearch";
import { LangToggle } from "../components/LangToggle";
import { LocaleProvider } from "../lib/i18n";

const geistSans = Geist({ variable: "--font-geist-sans", subsets: ["latin"] });
const geistMono = Geist_Mono({ variable: "--font-geist-mono", subsets: ["latin"] });

export const metadata: Metadata = {
  title: "Alpex Equity — IDX AI Trading",
  description: "Indonesian (IDX/BEI) AI equity trading dashboard. Paper-trading.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en" className={`${geistSans.variable} ${geistMono.variable} h-full antialiased`}>
      <head>
        <link
          rel="stylesheet"
          href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:opsz,wght,FILL,GRAD@20..48,100..700,0..1,-50..200&display=swap"
        />
      </head>
      <body className="min-h-full flex flex-col">
        <LocaleProvider>
          <header className="sticky top-0 z-20 border-b border-[var(--border)] bg-[var(--panel-2)]/80 backdrop-blur">
            <div className="mx-auto flex max-w-7xl items-center gap-6 px-5 py-3">
              <Link href="/" className="flex items-center gap-2 font-semibold tracking-tight">
                <span className="grid h-7 w-7 place-items-center rounded bg-sky-500/20 text-sky-300">A</span>
                <span>Alpex Equity</span>
                <span className="rounded bg-slate-700/60 px-1.5 py-0.5 text-[10px] font-medium text-slate-300">
                  IDX · PAPER
                </span>
              </Link>
              <nav className="hidden items-center gap-4 text-sm text-slate-300 sm:flex">
                <Link href="/" className="hover:text-white">Dashboard</Link>
                <Link href="/settings" className="hover:text-white">Settings</Link>
                <a href="http://localhost:8000/docs" target="_blank" rel="noreferrer" className="hover:text-white">API</a>
              </nav>
              <div className="ml-auto flex items-center gap-3">
                <LangToggle />
                <div className="w-full max-w-xs">
                  <SymbolSearch />
                </div>
              </div>
            </div>
          </header>
          <main className="mx-auto w-full max-w-[1600px] flex-1 px-4 py-6 sm:px-6">{children}</main>
          <footer className="border-t border-[var(--border)] px-5 py-4 text-center text-xs text-slate-500">
            Alpex Equity System · Paper-trading only until the 60-day validation gate (PRD §26).
          </footer>
        </LocaleProvider>
      </body>
    </html>
  );
}
