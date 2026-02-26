"use client";

import { Button } from "@/components/ui/button";
import { api } from "@/lib/api";

function saveBlob(blob: Blob, filename: string) {
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  window.URL.revokeObjectURL(url);
}

export function ExportButtons() {
  const download = async (path: string, filename: string) => {
    const res = await api.get(path, { responseType: "blob" });
    saveBlob(res.data, filename);
  };

  return (
    <div className="flex flex-wrap gap-2">
      <Button onClick={() => download("/api/exports/summary.csv", "summary.csv")}>Descargar CSV</Button>
      <Button variant="outline" onClick={() => download("/api/exports/summary.xlsx", "summary.xlsx")}>
        Descargar XLSX
      </Button>
    </div>
  );
}
