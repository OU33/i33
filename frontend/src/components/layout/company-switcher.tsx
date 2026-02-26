"use client";

import { useAuth } from "@/lib/auth-context";
import { Select } from "@/components/ui/select";

export function CompanySwitcher() {
  const { companies, activeCompanyId, setActiveCompanyId } = useAuth();

  return (
    <div className="w-full max-w-xs">
      <Select
        value={activeCompanyId ?? ""}
        onChange={(v) => setActiveCompanyId(v || null)}
        options={companies.map((company) => ({ value: company.id, label: company.name }))}
        placeholder="Empresa activa"
      />
    </div>
  );
}
