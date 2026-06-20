import { useTranslation } from "react-i18next";
import type React from "react";
import type { Officer } from "../types";

type Page = "dashboard" | "cases" | "evidence" | "forensics" | "fir" | "graph" | "heatmap" | "alerts";

export function Layout({
  officer,
  page,
  setPage,
  children
}: {
  officer: Officer;
  page: Page;
  setPage: (page: Page) => void;
  children: React.ReactNode;
}) {
  const { t, i18n } = useTranslation();
  const tabs: Page[] = ["dashboard", "cases", "evidence", "forensics", "fir", "graph", "heatmap", "alerts"];
  return (
    <div className="min-h-screen">
      <aside className="fixed inset-y-0 left-0 w-72 border-r border-slate-800 bg-slate-950 p-5">
        <h1 className="text-2xl font-bold text-kavach-cyan">{t("app")}</h1>
        <p className="mt-2 text-sm text-slate-400">{officer.name} · {officer.role}</p>
        <nav className="mt-8 grid gap-2">
          {tabs.map((tab) => (
            <button key={tab} className={`tab text-left ${page === tab ? "tab-active" : ""}`} onClick={() => setPage(tab)}>
              {t(tab)}
            </button>
          ))}
        </nav>
        <button className="btn mt-8" onClick={() => i18n.changeLanguage(i18n.language === "en" ? "hi" : "en")}>
          EN / हिन्दी
        </button>
      </aside>
      <main className="ml-72 p-8">{children}</main>
    </div>
  );
}
