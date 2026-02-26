"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";

import { InvoiceFilters, type InvoiceFilterState } from "@/components/invoices/invoice-filters";
import { InvoiceTable } from "@/components/invoices/invoice-table";
import { AppShell } from "@/components/layout/app-shell";
import { Protected } from "@/components/layout/protected";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { api } from "@/lib/api";
import type { Invoice } from "@/lib/types";

export default function InvoicesPage() {
  const [rows, setRows] = useState<Invoice[]>([]);
  const [loading, setLoading] = useState(false);
  const [page, setPage] = useState(1);
  const pageSize = 10;

  const load = async (filters?: InvoiceFilterState) => {
    setLoading(true);
    const res = await api.get("/api/invoices/search", { params: filters });
    setRows(res.data || []);
    setLoading(false);
  };

  useEffect(() => {
    load().catch(() => setLoading(false));
  }, []);

  const paged = useMemo(() => rows.slice((page - 1) * pageSize, page * pageSize), [rows, page]);

  return (
    <Protected>
      <AppShell>
        <div className="mb-4 flex items-center justify-between">
          <h1 className="text-2xl font-bold">Facturas</h1>
          <Link href="/invoices/new">
            <Button>Nueva factura</Button>
          </Link>
        </div>
        <Card className="mb-4">
          <InvoiceFilters
            onApply={(filters) => {
              setPage(1);
              load(filters).catch(() => {});
            }}
          />
        </Card>

        {loading ? <p>Cargando...</p> : null}
        {!loading && rows.length === 0 ? <p className="text-slate-500">No hay facturas.</p> : null}
        {rows.length > 0 ? (
          <InvoiceTable rows={paged} page={page} totalPages={Math.ceil(rows.length / pageSize)} onPage={setPage} />
        ) : null}
      </AppShell>
    </Protected>
  );
}
