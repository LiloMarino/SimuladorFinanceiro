import { cva } from "class-variance-authority";

export const alertVariants = cva(
  "group/alert relative grid w-full gap-0.5 rounded-[10px] border text-left text-sm has-data-[slot=alert-action]:grid-cols-[1fr_auto] has-data-[slot=alert-action]:gap-x-3 has-[>svg]:grid-cols-[auto_1fr] has-[>svg]:gap-x-2 has-[>svg]:has-data-[slot=alert-action]:grid-cols-[auto_1fr_auto] *:[svg]:row-span-2 *:[svg]:translate-y-0.5 *:[svg]:text-current *:[svg:not([class*='size-'])]:size-4",
  {
    variants: {
      variant: {
        default: "bg-card text-card-foreground",
        muted: "border-transparent bg-subtle text-foreground",
        info: "border-info-border bg-info-soft text-foreground *:[svg]:text-primary",
        fund: "border-fund-border bg-fund-soft text-foreground *:[svg]:text-fund",
        government:
          "border-expansion-government-border bg-expansion-government-soft text-foreground *:[svg]:text-expansion-government",
        life: "border-expansion-life-border bg-expansion-life-soft text-foreground *:[svg]:text-expansion-life",
        bank: "border-expansion-bank-border bg-expansion-bank-soft text-foreground *:[svg]:text-expansion-bank",
        company:
          "border-expansion-company-border bg-expansion-company-soft text-foreground *:[svg]:text-expansion-company",
        success: "border-transparent bg-success-soft text-foreground *:[svg]:text-success",
        warning:
          "border-transparent bg-warning-soft text-foreground *:[svg]:text-warning *:data-[slot=alert-description]:text-foreground",
        destructive:
          "border-transparent bg-destructive-soft text-foreground *:data-[slot=alert-title]:text-destructive *:[svg]:text-destructive",
      },
      size: {
        default: "px-3.5 py-2.5",
        sm: "px-3 py-1.5",
      },
      tone: {
        muted: "",
        strong: "*:data-[slot=alert-description]:text-foreground",
      },
    },
    defaultVariants: {
      variant: "default",
      size: "default",
      tone: "muted",
    },
  },
);
