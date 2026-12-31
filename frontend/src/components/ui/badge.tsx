import * as React from "react";
import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "@/lib/utils";

const badgeVariants = cva(
  "inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-medium tabular-nums transition-colors",
  {
    variants: {
      variant: {
        default: "border-border-strong bg-elevated text-foreground",
        accent: "border-accent/40 bg-accent/15 text-accent",
        running: "border-status-running/40 bg-status-running/15 text-status-running",
        passed: "border-status-passed/40 bg-status-passed/15 text-status-passed",
        hitl: "border-status-hitl/40 bg-status-hitl/15 text-status-hitl",
        failed: "border-status-failed/40 bg-status-failed/15 text-status-failed",
        muted: "border-border-subtle bg-transparent text-muted-foreground",
      },
    },
    defaultVariants: {
      variant: "default",
    },
  }
);

export interface BadgeProps
  extends React.HTMLAttributes<HTMLSpanElement>,
    VariantProps<typeof badgeVariants> {}

export function Badge({ className, variant, ...props }: BadgeProps) {
  return <span className={cn(badgeVariants({ variant }), className)} {...props} />;
}
