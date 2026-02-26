"use client";

import { Dialog } from "@/components/ui/dialog";

export function DocumentPreviewModal({ open, onClose, url }: { open: boolean; onClose: () => void; url: string | null }) {
  return (
    <Dialog open={open} onClose={onClose} title="Vista previa documento">
      {url ? <iframe title="preview" src={url} className="h-[70vh] w-full rounded border" /> : <p>Sin URL</p>}
    </Dialog>
  );
}
