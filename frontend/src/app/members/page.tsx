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
import { useAuth } from "@/lib/auth-context";
import { api } from "@/lib/api";

export default function MembersPage() {
  const { activeCompanyId } = useAuth();
  const [members, setMembers] = useState<any[]>([]);
  const [invitations, setInvitations] = useState<any[]>([]);
  const [email, setEmail] = useState("");
  const [role, setRole] = useState("viewer");
  const { toast } = useToast();

  const load = async () => {
    if (!activeCompanyId) return;
    const [m, i] = await Promise.all([
      api.get(`/api/companies/${activeCompanyId}/members`),
      api.get(`/api/companies/${activeCompanyId}/invitations`)
    ]);
    setMembers(m.data || []);
    setInvitations(i.data || []);
  };

  useEffect(() => {
    load().catch(() => {});
  }, [activeCompanyId]);

  return (
    <Protected>
      <AppShell>
        <h1 className="mb-4 text-2xl font-bold">Miembros e invitaciones</h1>
        <Card className="mb-4 grid gap-2 md:grid-cols-3">
          <Input placeholder="Email invitado" value={email} onChange={(e) => setEmail(e.target.value)} />
          <Select
            value={role}
            onChange={setRole}
            options={[
              { value: "admin", label: "admin" },
              { value: "accountant", label: "accountant" },
              { value: "viewer", label: "viewer" }
            ]}
          />
          <Button
            onClick={async () => {
              if (!activeCompanyId) return;
              try {
                await api.post(`/api/companies/${activeCompanyId}/invitations`, { invited_email: email, role });
                setEmail("");
                await load();
                toast({ title: "Invitación creada" });
              } catch (error: any) {
                toast({ title: "Error", description: error?.response?.data?.detail, variant: "destructive" });
              }
            }}
          >
            Invitar
          </Button>
        </Card>

        <Card className="mb-4">
          <h2 className="mb-2 font-semibold">Miembros</h2>
          <div className="overflow-x-auto">
            <Table>
              <thead>
                <tr>
                  <Th>Email</Th>
                  <Th>Nombre</Th>
                  <Th>Rol</Th>
                </tr>
              </thead>
              <tbody>
                {members.map((m) => (
                  <tr key={m.id}>
                    <Td>{m.email}</Td>
                    <Td>{m.full_name}</Td>
                    <Td>{m.role}</Td>
                  </tr>
                ))}
              </tbody>
            </Table>
          </div>
        </Card>

        <Card>
          <h2 className="mb-2 font-semibold">Invitaciones</h2>
          <div className="overflow-x-auto">
            <Table>
              <thead>
                <tr>
                  <Th>Email</Th>
                  <Th>Rol</Th>
                  <Th>Token</Th>
                  <Th>Estado</Th>
                </tr>
              </thead>
              <tbody>
                {invitations.map((inv) => (
                  <tr key={inv.id}>
                    <Td>{inv.invited_email}</Td>
                    <Td>{inv.role}</Td>
                    <Td className="font-mono text-xs">{inv.token}</Td>
                    <Td>{inv.accepted ? "Aceptada" : "Pendiente"}</Td>
                  </tr>
                ))}
              </tbody>
            </Table>
          </div>
        </Card>
      </AppShell>
    </Protected>
  );
}
