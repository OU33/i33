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
import type { Vendor } from "@/lib/types";

export default function VendorsPage() {
  const [rows, setRows] = useState<Vendor[]>([]);
  const [name, setName] = useState("");
  const [taxId, setTaxId] = useState("");
  const { toast } = useToast();

  const load = () => api.get("/api/vendors").then((res) => setRows(res.data || []));

  useEffect(() => {
    load().catch(() => {});
  }, []);

  return (
    <Protected>
      <AppShell>
        <h1 className="mb-4 text-2xl font-bold">Proveedores</h1>
        <Card className="mb-4 flex flex-col gap-2 md:flex-row">
          <Input placeholder="Nombre" value={name} onChange={(e) => setName(e.target.value)} />
          <Input placeholder="NIF/CIF" value={taxId} onChange={(e) => setTaxId(e.target.value)} />
          <Button
            onClick={async () => {
              try {
                await api.post("/api/vendors", { name, tax_id: taxId || null });
                setName("");
                setTaxId("");
                await load();
                toast({ title: "Proveedor creado" });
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
                <Th>NIF/CIF</Th>
              </tr>
            </thead>
            <tbody>
              {rows.map((row) => (
                <tr key={row.id}>
                  <Td>{row.name}</Td>
                  <Td>{row.tax_id || "-"}</Td>
                </tr>
              ))}
            </tbody>
          </Table>
        </div>
      </AppShell>
    </Protected>
  );
}
