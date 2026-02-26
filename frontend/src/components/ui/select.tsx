import { cn } from "@/lib/utils";

export function Select({
  value,
  onChange,
  options,
  placeholder,
  className
}: {
  value?: string;
  onChange: (value: string) => void;
  options: { value: string; label: string }[];
  placeholder?: string;
  className?: string;
}) {
  return (
    <select
      value={value ?? ""}
      onChange={(e) => onChange(e.target.value)}
      className={cn("h-9 w-full rounded-md border border-slate-300 bg-white px-3 text-sm", className)}
    >
      <option value="">{placeholder ?? "Seleccionar"}</option>
      {options.map((option) => (
        <option key={option.value} value={option.value}>
          {option.label}
        </option>
      ))}
    </select>
  );
}
