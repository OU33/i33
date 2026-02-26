"use client";

import { useParams } from "next/navigation";
import { useEffect, useState } from "react";

import { DocumentPreviewModal } from "@/components/documents/document-preview-modal";
import { AppShell } from "@/components/layout/app-shell";
import { Protected } from "@/components/layout/protected";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { useToast } from "@/hooks/use-toast";
import { api } from "@/lib/api";
import type { Invoice } from "@/lib/types";

export default function InvoiceDetailPage() {
  const params = useParams<{ id: string }>();
  const id = params.id;
  const [invoice, setInvoice] = useState<Invoice | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [openModal, setOpenModal] = useState(false);
  const { toast } = useToast();

  const load = () => api.get(`/api/invoices/${id}`).then((res) => setInvoice(res.data));

  useEffect(() => {
    load().catch(() => {});
  }, [id]);

  if (!invoice) {
    return (
      <Protected>
        <AppShell>
          <p>Cargando...</p>
        </AppShell>
      </Protected>
    );
  }

  return (
    <Protected>
      <AppShell>
        <h1 className="mb-4 text-2xl font-bold">Factura {invoice.invoice_number}</h1>
        <Card className="space-y-3">
          <div className="grid gap-3 md:grid-cols-3">
            <div>
              <Label>Base</Label>
              <Input
                defaultValue={invoice.base_amount}
                onBlur={async (e) => {
                  await api.patch(`/api/invoices/${id}`, { base_amount: e.target.value });
                  toast({ title: "Actualizado" });
                  load();
                }}
              />
            </div>
            <div>
              <Label>IVA</Label>
              <Input
                defaultValue={invoice.vat_amount}
                onBlur={async (e) => {
                  await api.patch(`/api/invoices/${id}`, { vat_amount: e.target.value });
                  toast({ title: "Actualizado" });
                  load();
                }}
              />
            </div>
            <div>
              <Label>Total</Label>
              <Input
                defaultValue={invoice.total_amount}
                onBlur={async (e) => {
                  await api.patch(`/api/invoices/${id}`, { total_amount: e.target.value });
                  toast({ title: "Actualizado" });
                  load();
                }}
              />
            </div>
          </div>

          <div className="flex flex-wrap gap-2">
            <Button
              onClick={async () => {
                await api.post(`/api/invoices/${id}/confirm`, { status: "confirmed" });
                toast({ title: "Factura confirmada" });
                load();
              }}
            >
              Confirmar
            </Button>
            <Button
              variant="outline"
              onClick={async () => {
                const dupes = await api.get(`/api/invoices/${id}/possible-duplicates`);
                toast({ title: `Posibles duplicados: ${dupes.data.length}` });
              }}
            >
              Buscar duplicados
            </Button>
            {invoice.document_id ? (
              <>
                <Button
                  variant="outline"
                  onClick={async () => {
                    const res = await api.get(`/api/documents/${invoice.document_id}/preview-url`);
                    setPreviewUrl(res.data.url);
                    setOpenModal(true);
                  }}
                >
                  Preview documento
                </Button>
                <Button
                  variant="outline"
                  onClick={async () => {
                    const res = await api.get(`/api/documents/${invoice.document_id}/download-url`);
                    window.open(res.data.url, "_blank");
                  }}
                >
                  Descargar documento
                </Button>
              </>
            ) : null}
          </div>
        </Card>
        <DocumentPreviewModal open={openModal} onClose={() => setOpenModal(false)} url={previewUrl} />
      </AppShell>
    </Protected>
  );
}
