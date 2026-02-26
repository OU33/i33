"use client";

import { useEffect, useState } from "react";
import { useForm } from "react-hook-form";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select } from "@/components/ui/select";
import { Textarea } from "@/components/ui/textarea";
import { useToast } from "@/hooks/use-toast";
import { api } from "@/lib/api";
import type { Category, Project, Vendor } from "@/lib/types";

export function InvoiceForm({ onSaved }: { onSaved?: (id: string) => void }) {
  const { register, setValue, handleSubmit, watch } = useForm<any>({
    defaultValues: { source: "manual", invoice_number: "SIN-NUM", currency: "EUR" }
  });
  const [projects, setProjects] = useState<Project[]>([]);
  const [vendors, setVendors] = useState<Vendor[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [ocrLowConfidence, setOcrLowConfidence] = useState<Record<string, boolean>>({});
  const [duplicateHint, setDuplicateHint] = useState<string | null>(null);
  const [ocrText, setOcrText] = useState<string>("");
  const [loadingOCR, setLoadingOCR] = useState(false);
  const { toast } = useToast();

  const mode = watch("mode") || "manual";

  useEffect(() => {
    Promise.all([api.get("/api/projects"), api.get("/api/vendors"), api.get("/api/categories")])
      .then(([p, v, c]) => {
        setProjects(p.data || []);
        setVendors(v.data || []);
        setCategories(c.data || []);
      })
      .catch(() => {});
  }, []);

  const runOCR = async (file: File) => {
    setLoadingOCR(true);
    try {
      const form = new FormData();
      form.append("file", file);
      const res = await api.post("/api/invoices/ocr-extract", form);
      const proposed = res.data.proposed_fields || {};
      setValue("invoice_number", proposed.invoice_number || "SIN-NUM");
      setValue("issue_date", proposed.issue_date || "");
      setValue("base_amount", proposed.base_amount || "0.00");
      setValue("vat_amount", proposed.vat_amount || "0.00");
      setValue("total_amount", proposed.total_amount || "0.00");
      setDuplicateHint(res.data.possible_duplicate_by_sha256 ? "Posible duplicado por SHA256" : null);
      setOcrText(res.data.extracted_text || "");
      const confidence = res.data.confidence_by_field || {};
      const low: Record<string, boolean> = {};
      Object.keys(confidence).forEach((key) => {
        low[key] = Number(confidence[key]) < 0.6;
      });
      setOcrLowConfidence(low);
      toast({ title: "OCR completado" });
    } catch (error: any) {
      toast({ title: "Error OCR", description: error?.response?.data?.detail || "No se pudo procesar", variant: "destructive" });
    } finally {
      setLoadingOCR(false);
    }
  };

  return (
    <div className="space-y-4">
      <Card>
        <div className="mb-3 flex gap-2">
          <Button type="button" variant={mode === "manual" ? "default" : "outline"} onClick={() => setValue("mode", "manual")}>
            Manual
          </Button>
          <Button type="button" variant={mode === "ocr" ? "default" : "outline"} onClick={() => setValue("mode", "ocr")}>
            OCR
          </Button>
        </div>

        {mode === "ocr" ? (
          <div className="space-y-2">
            <Label>Subir PDF/imagen</Label>
            <Input
              type="file"
              accept=".pdf,image/*"
              onChange={(e) => {
                const file = e.target.files?.[0];
                if (file) runOCR(file);
              }}
            />
            {loadingOCR ? <p className="text-sm text-slate-500">Procesando OCR...</p> : null}
            {duplicateHint ? <p className="text-sm text-amber-700">{duplicateHint}</p> : null}
          </div>
        ) : null}

        <form
          className="mt-4 grid gap-3 md:grid-cols-2"
          onSubmit={handleSubmit(async (values) => {
            try {
              const payload = {
                project_id: values.project_id,
                vendor_id: values.vendor_id,
                category_id: values.category_id || null,
                document_id: values.document_id || null,
                invoice_number: values.invoice_number || "SIN-NUM",
                issue_date: values.issue_date,
                base_amount: values.base_amount,
                vat_amount: values.vat_amount,
                total_amount: values.total_amount,
                currency: values.currency || "EUR",
                notes: values.notes || null,
                source: mode === "ocr" ? "ocr" : "manual"
              };
              const res = await api.post("/api/invoices", payload);
              toast({ title: "Factura creada" });
              onSaved?.(res.data.id);
            } catch (error: any) {
              toast({ title: "Error guardando", description: error?.response?.data?.detail || "Error", variant: "destructive" });
            }
          })}
        >
          <div className="md:col-span-2 grid gap-3 md:grid-cols-3">
            <div>
              <Label>Obra</Label>
              <Select options={projects.map((p) => ({ value: p.id, label: p.name }))} onChange={(v) => setValue("project_id", v)} />
            </div>
            <div>
              <Label>Proveedor</Label>
              <Select options={vendors.map((v) => ({ value: v.id, label: v.name }))} onChange={(v) => setValue("vendor_id", v)} />
            </div>
            <div>
              <Label>Categoría</Label>
              <Select options={categories.map((c) => ({ value: c.id, label: c.name }))} onChange={(v) => setValue("category_id", v)} />
            </div>
          </div>

          <div>
            <Label>Número factura</Label>
            <Input className={ocrLowConfidence.invoice_number ? "border-amber-500" : ""} {...register("invoice_number", { required: true })} />
          </div>
          <div>
            <Label>Fecha</Label>
            <Input type="date" className={ocrLowConfidence.issue_date ? "border-amber-500" : ""} {...register("issue_date", { required: true })} />
          </div>

          <div>
            <Label>Base</Label>
            <Input className={ocrLowConfidence.base_amount ? "border-amber-500" : ""} {...register("base_amount", { required: true })} />
          </div>
          <div>
            <Label>IVA</Label>
            <Input className={ocrLowConfidence.vat_amount ? "border-amber-500" : ""} {...register("vat_amount", { required: true })} />
          </div>
          <div>
            <Label>Total</Label>
            <Input className={ocrLowConfidence.total_amount ? "border-amber-500" : ""} {...register("total_amount", { required: true })} />
          </div>
          <div>
            <Label>Moneda</Label>
            <Input {...register("currency", { required: true })} />
          </div>

          <div className="md:col-span-2">
            <Label>Notas</Label>
            <Textarea rows={3} {...register("notes")} />
          </div>

          <div className="md:col-span-2 flex justify-end">
            <Button type="submit">Guardar factura</Button>
          </div>
        </form>
      </Card>

      {ocrText ? (
        <Card>
          <h3 className="mb-2 font-semibold">Texto extraído OCR</h3>
          <pre className="max-h-60 overflow-auto whitespace-pre-wrap text-xs text-slate-700">{ocrText}</pre>
        </Card>
      ) : null}
    </div>
  );
}
