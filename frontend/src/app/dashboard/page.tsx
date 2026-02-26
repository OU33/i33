"use client";

import { useEffect, useState } from "react";

import { AppShell } from "@/components/layout/app-shell";
import { Protected } from "@/components/layout/protected";
import { ProviderAccordion } from "@/components/dashboard/provider-accordion";
import { Card } from "@/components/ui/card";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

export default function DashboardPage() {
  const { activeCompanyId } = useAuth();
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!activeCompanyId) return;
    setLoading(true);
    api
      .get("/api/dashboards/company")
      .then((res) => setData(res.data))
      .finally(() => setLoading(false));
  }, [activeCompanyId]);

  return (
    <Protected>
      <AppShell>
        <h1 className="mb-4 text-2xl font-bold">Dashboard Empresa</h1>
        {loading ? <p>Cargando...</p> : null}
        {!loading && !data ? <p className="text-slate-500">Sin datos</p> : null}
        {data ? (
          <div className="space-y-4">
            <div className="grid gap-3 md:grid-cols-3">
              <Card>Base total: {data.kpis?.base_total ?? 0}</Card>
              <Card>IVA total: {data.kpis?.vat_total ?? 0}</Card>
              <Card>Total: {data.kpis?.grand_total ?? 0}</Card>
            </div>
            <Card>
              <h2 className="mb-2 font-semibold">Por categoría</h2>
              <pre className="text-xs">{JSON.stringify(data.by_category ?? [], null, 2)}</pre>
            </Card>
            <Card>
              <h2 className="mb-2 font-semibold">Tendencia mensual</h2>
              <pre className="text-xs">{JSON.stringify(data.monthly_trend ?? [], null, 2)}</pre>
            </Card>
            <div>
              <h2 className="mb-2 font-semibold">Proveedores</h2>
              <ProviderAccordion items={data.vendors_accordion_summary ?? []} />
            </div>
          </div>
        ) : null}
      </AppShell>
    </Protected>
  );
}
