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
import type { Category } from "@/lib/types";

export default function CategoriesPage() {
  const [rows, setRows] = useState<Category[]>([]);
  const [name, setName] = useState("");
  const { toast } = useToast();

  const load = () => api.get("/api/categories").then((res) => setRows(res.data || []));

  useEffect(() => {
    load().catch(() => {});
  }, []);

  return (
    <Protected>
      <AppShell>
        <h1 className="mb-4 text-2xl font-bold">Categorías</h1>
        <Card className="mb-4 flex gap-2">
          <Input placeholder="Nombre categoría" value={name} onChange={(e) => setName(e.target.value)} />
          <Button
            onClick={async () => {
              try {
                await api.post("/api/categories", { name });
                setName("");
                await load();
                toast({ title: "Categoría creada" });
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
              </tr>
            </thead>
            <tbody>
              {rows.map((row) => (
                <tr key={row.id}>
                  <Td>{row.name}</Td>
                </tr>
              ))}
            </tbody>
          </Table>
        </div>
      </AppShell>
    </Protected>
  );
}
