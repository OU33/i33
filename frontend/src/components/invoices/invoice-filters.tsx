"use client";

import { useState } from "react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";

export type InvoiceFilterState = {
  invoice_number?: string;
  issue_date_from?: string;
  issue_date_to?: string;
  min_total?: string;
  max_total?: string;
};

export function InvoiceFilters({ onApply }: { onApply: (filters: InvoiceFilterState) => void }) {
  const [filters, setFilters] = useState<InvoiceFilterState>({});

  return (
    <div className="grid gap-2 md:grid-cols-6">
      <Input placeholder="Número" onChange={(e) => setFilters((p) => ({ ...p, invoice_number: e.target.value }))} />
      <Input type="date" onChange={(e) => setFilters((p) => ({ ...p, issue_date_from: e.target.value }))} />
      <Input type="date" onChange={(e) => setFilters((p) => ({ ...p, issue_date_to: e.target.value }))} />
      <Input placeholder="Min total" onChange={(e) => setFilters((p) => ({ ...p, min_total: e.target.value }))} />
      <Input placeholder="Max total" onChange={(e) => setFilters((p) => ({ ...p, max_total: e.target.value }))} />
      <Button onClick={() => onApply(filters)}>Filtrar</Button>
    </div>
  );
}
