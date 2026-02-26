"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import { AppShell } from "@/components/layout/app-shell";
import { Protected } from "@/components/layout/protected";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Table, Td, Th } from "@/components/ui/table";
import { useToast } from "@/hooks/use-toast";
import { api } from "@/lib/api";
import type { Project } from "@/lib/types";

export default function ProjectsPage() {
  const [rows, setRows] = useState<Project[]>([]);
  const [name, setName] = useState("");
  const [code, setCode] = useState("");
  const { toast } = useToast();

  const load = () => api.get("/api/projects").then((res) => setRows(res.data || []));

  useEffect(() => {
    load().catch(() => {});
  }, []);

  return (
    <Protected>
      <AppShell>
        <h1 className="mb-4 text-2xl font-bold">Obras</h1>
        <Card className="mb-4 flex flex-col gap-2 md:flex-row">
          <Input placeholder="Nombre" value={name} onChange={(e) => setName(e.target.value)} />
          <Input placeholder="Código" value={code} onChange={(e) => setCode(e.target.value)} />
          <Button
            onClick={async () => {
              try {
                await api.post("/api/projects", { name, code });
                setName("");
                setCode("");
                await load();
                toast({ title: "Obra creada" });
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
                <Th>Código</Th>
                <Th></Th>
              </tr>
            </thead>
            <tbody>
              {rows.map((row) => (
                <tr key={row.id}>
                  <Td>{row.name}</Td>
                  <Td>{row.code || "-"}</Td>
                  <Td>
                    <Link className="underline" href={`/projects/${row.id}/dashboard`}>
                      Dashboard obra
                    </Link>
                  </Td>
                </tr>
              ))}
            </tbody>
          </Table>
        </div>
      </AppShell>
    </Protected>
  );
}
