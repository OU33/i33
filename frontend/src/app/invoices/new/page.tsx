"use client";

import { useRouter } from "next/navigation";

import { InvoiceForm } from "@/components/invoices/invoice-form";
import { AppShell } from "@/components/layout/app-shell";
import { Protected } from "@/components/layout/protected";

export default function InvoiceNewPage() {
  const router = useRouter();
  return (
    <Protected>
      <AppShell>
        <h1 className="mb-4 text-2xl font-bold">Nueva factura</h1>
        <InvoiceForm onSaved={(id) => router.push(`/invoices/${id}`)} />
      </AppShell>
    </Protected>
  );
}
