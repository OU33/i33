"use client";

import { useState } from "react";

export function SimpleTabs({
  tabs,
  defaultValue
}: {
  tabs: { key: string; label: string; content: React.ReactNode }[];
  defaultValue?: string;
}) {
  const [active, setActive] = useState(defaultValue ?? tabs[0]?.key);
  return (
    <div>
      <div className="mb-3 flex flex-wrap gap-2">
        {tabs.map((tab) => (
          <button
            key={tab.key}
            onClick={() => setActive(tab.key)}
            className={`rounded-md px-3 py-1 text-sm ${active === tab.key ? "bg-slate-900 text-white" : "bg-slate-100"}`}
          >
            {tab.label}
          </button>
        ))}
      </div>
      {tabs.find((tab) => tab.key === active)?.content}
    </div>
  );
}
