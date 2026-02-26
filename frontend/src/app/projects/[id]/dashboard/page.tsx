"use client";

import { useParams } from "next/navigation";
import { useEffect, useState } from "react";

import { AppShell } from "@/components/layout/app-shell";
import { Protected } from "@/components/layout/protected";
import { Card } from "@/components/ui/card";
import { api } from "@/lib/api";

export default function ProjectDashboardPage() {
  const params = useParams<{ id: string }>();
  const [data, setData] = useState<any>(null);

  useEffect(() => {
    api.get(`/api/dashboards/project/${params.id}`).then((res) => setData(res.data)).catch(() => {});
  }, [params.id]);

  return (
    <Protected>
      <AppShell>
        <h1 className="mb-4 text-2xl font-bold">Dashboard de obra</h1>
        {!data ? <p>Cargando...</p> : null}
        {data ? (
          <div className="grid gap-3 md:grid-cols-3">
            <Card>Base total: {data.kpis?.base_total ?? 0}</Card>
            <Card>IVA total: {data.kpis?.vat_total ?? 0}</Card>
            <Card>Total: {data.kpis?.grand_total ?? 0}</Card>
          </div>
        ) : null}
      </AppShell>
    </Protected>
  );
}
