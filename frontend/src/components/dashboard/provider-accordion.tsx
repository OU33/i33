"use client";

import { useState } from "react";

import { Card } from "@/components/ui/card";

type ProviderSummary = { vendor: string; base_total: number; vat_total: number; invoice_count: number; invoices?: { id: string; invoice_number: string; total_amount: number }[] };

export function ProviderAccordion({ items }: { items: ProviderSummary[] }) {
  const [open, setOpen] = useState<string | null>(null);

  return (
    <div className="space-y-2">
      {items.map((item) => (
        <Card key={item.vendor} className="p-3">
          <button className="flex w-full items-center justify-between text-left" onClick={() => setOpen(open === item.vendor ? null : item.vendor)}>
            <span className="font-medium">{item.vendor}</span>
            <span className="text-sm text-slate-600">
              Base {item.base_total.toFixed(2)} · IVA {item.vat_total.toFixed(2)} · {item.invoice_count} facturas
            </span>
          </button>
          {open === item.vendor ? (
            <div className="mt-2 space-y-1 text-sm">
              {item.invoices?.length ? (
                item.invoices.map((inv) => (
                  <div key={inv.id} className="flex justify-between rounded bg-slate-50 px-2 py-1">
                    <span>{inv.invoice_number}</span>
                    <span>{inv.total_amount.toFixed(2)}</span>
                  </div>
                ))
              ) : (
                <p className="text-slate-500">Sin detalle de facturas.</p>
              )}
            </div>
          ) : null}
        </Card>
      ))}
    </div>
  );
}
