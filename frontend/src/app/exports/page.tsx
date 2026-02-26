"use client";

import { AppShell } from "@/components/layout/app-shell";
import { Protected } from "@/components/layout/protected";
import { ExportButtons } from "@/components/exports/export-buttons";

export default function ExportsPage() {
  return (
    <Protected>
      <AppShell>
        <h1 className="mb-4 text-2xl font-bold">Exportaciones</h1>
        <p className="mb-4 text-sm text-slate-600">Descarga el resumen agrupado por empresa y categoría.</p>
        <ExportButtons />
      </AppShell>
    </Protected>
  );
}
