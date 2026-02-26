import * as React from "react";

import { cn } from "@/lib/utils";

const Textarea = React.forwardRef<HTMLTextAreaElement, React.ComponentProps<"textarea">>(({ className, ...props }, ref) => {
  return <textarea ref={ref} className={cn("w-full rounded-md border border-slate-300 p-2 text-sm", className)} {...props} />;
});
Textarea.displayName = "Textarea";

export { Textarea };
