"use client";

import { useEffect, useState } from "react";

import { AppShell } from "@/components/layout/app-shell";
import { Protected } from "@/components/layout/protected";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Table, Td, Th } from "@/components/ui/table";
import { useToast } from "@/hooks/use-toast";
import { api } from "@/lib/api";
import type { LaborEmployee } from "@/lib/types";

export default function LaborEmployeesPage() {
  const [rows, setRows] = useState<LaborEmployee[]>([]);
  const [fullName, setFullName] = useState("");
  const [costPerDay, setCostPerDay] = useState("");
  const [costPerHour, setCostPerHour] = useState("");
  const { toast } = useToast();

  const load = () => api.get("/api/labor/employees").then((res) => setRows(res.data || []));
  useEffect(() => {
    load().catch(() => {});
  }, []);

  return (
    <Protected>
      <AppShell>
        <h1 className="mb-4 text-2xl font-bold">Empleados</h1>
        <Card className="mb-4 grid gap-2 md:grid-cols-4">
          <Input placeholder="Nombre" value={fullName} onChange={(e) => setFullName(e.target.value)} />
          <Input placeholder="Coste día" value={costPerDay} onChange={(e) => setCostPerDay(e.target.value)} />
          <Input placeholder="Coste hora" value={costPerHour} onChange={(e) => setCostPerHour(e.target.value)} />
          <Button
            onClick={async () => {
              try {
                await api.post("/api/labor/employees", {
                  full_name: fullName,
                  cost_per_day: costPerDay || null,
                  cost_per_hour: costPerHour || null
                });
                setFullName("");
                setCostPerDay("");
                setCostPerHour("");
                load();
                toast({ title: "Empleado creado" });
              } catch (error: any) {
                toast({ title: "Error", description: error?.response?.data?.detail, variant: "destructive" });
              }
            }}
          >
            Crear
          </Button>
        </Card>

        <div className="overflow-x-auto rounded-lg border bg-white">
          <Table>
            <thead>
              <tr>
                <Th>Nombre</Th>
                <Th>Coste día</Th>
                <Th>Coste hora</Th>
              </tr>
            </thead>
            <tbody>
              {rows.map((row) => (
                <tr key={row.id}>
                  <Td>{row.full_name}</Td>
                  <Td>{row.cost_per_day || "-"}</Td>
                  <Td>{row.cost_per_hour || "-"}</Td>
                </tr>
              ))}
            </tbody>
          </Table>
        </div>
      </AppShell>
    </Protected>
  );
}
