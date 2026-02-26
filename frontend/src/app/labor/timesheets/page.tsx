"use client";

import { useEffect, useState } from "react";

import { AppShell } from "@/components/layout/app-shell";
import { Protected } from "@/components/layout/protected";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Select } from "@/components/ui/select";
import { Table, Td, Th } from "@/components/ui/table";
import { useToast } from "@/hooks/use-toast";
import { api } from "@/lib/api";
import type { LaborEmployee, LaborTimesheet, Project } from "@/lib/types";

export default function LaborTimesheetsPage() {
  const [rows, setRows] = useState<LaborTimesheet[]>([]);
  const [projects, setProjects] = useState<Project[]>([]);
  const [employees, setEmployees] = useState<LaborEmployee[]>([]);
  const [form, setForm] = useState<any>({});
  const { toast } = useToast();

  const load = () => api.get("/api/labor/timesheets").then((res) => setRows(res.data || []));

  useEffect(() => {
    Promise.all([load(), api.get("/api/projects"), api.get("/api/labor/employees")])
      .then(([, p, e]) => {
        setProjects(p.data || []);
        setEmployees(e.data || []);
      })
      .catch(() => {});
  }, []);

  return (
    <Protected>
      <AppShell>
        <h1 className="mb-4 text-2xl font-bold">Partes de mano de obra</h1>
        <Card className="mb-4 grid gap-2 md:grid-cols-6">
          <Select options={projects.map((p) => ({ value: p.id, label: p.name }))} onChange={(v) => setForm((f: any) => ({ ...f, project_id: v }))} />
          <Select options={employees.map((e) => ({ value: e.id, label: e.full_name }))} onChange={(v) => setForm((f: any) => ({ ...f, employee_id: v }))} />
          <Input type="date" onChange={(e) => setForm((f: any) => ({ ...f, work_date: e.target.value }))} />
          <Input placeholder="Días" onChange={(e) => setForm((f: any) => ({ ...f, days_worked: e.target.value }))} />
          <Input placeholder="Horas" onChange={(e) => setForm((f: any) => ({ ...f, hours_worked: e.target.value }))} />
          <Button
            onClick={async () => {
              try {
                await api.post("/api/labor/timesheets", { ...form, notes: form.notes || null });
                await load();
                toast({ title: "Parte creado" });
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
                <Th>Fecha</Th>
                <Th>Project</Th>
                <Th>Empleado</Th>
                <Th>Días</Th>
                <Th>Horas</Th>
                <Th>Coste</Th>
              </tr>
            </thead>
            <tbody>
              {rows.map((row) => (
                <tr key={row.id}>
                  <Td>{row.work_date}</Td>
                  <Td>{row.project_id}</Td>
                  <Td>{row.employee_id}</Td>
                  <Td>{row.days_worked || "-"}</Td>
                  <Td>{row.hours_worked || "-"}</Td>
                  <Td>{row.cost_amount}</Td>
                </tr>
              ))}
            </tbody>
          </Table>
        </div>
      </AppShell>
    </Protected>
  );
}
