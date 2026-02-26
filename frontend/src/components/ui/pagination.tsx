import { Button } from "@/components/ui/button";

export function Pagination({ page, total, onPage }: { page: number; total: number; onPage: (p: number) => void }) {
  return (
    <div className="mt-3 flex items-center justify-end gap-2">
      <Button variant="outline" size="sm" disabled={page <= 1} onClick={() => onPage(page - 1)}>
        Anterior
      </Button>
      <span className="text-xs text-slate-600">
        Página {page} / {Math.max(1, total)}
      </span>
      <Button variant="outline" size="sm" disabled={page >= total} onClick={() => onPage(page + 1)}>
        Siguiente
      </Button>
    </div>
  );
}
