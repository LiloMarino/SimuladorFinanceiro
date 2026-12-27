import { useMemo } from "react";
import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "@/shared/lib/utils";

import { Label } from "@/shared/components/ui/label";
import { Separator } from "@/shared/components/ui/separator";
import { TriangleAlert } from "lucide-react";

function FieldSet({ className, ...props }: React.ComponentProps<"fieldset">) {
  return (
    <fieldset
      data-slot="field-set"
      className={cn(
        "flex flex-col gap-4 has-[>[data-slot=checkbox-group]]:gap-3 has-[>[data-slot=radio-group]]:gap-3",
        className,
      )}
      {...props}
    />
  );
}

function FieldLegend({
  className,
  variant = "legend",
  ...props
}: React.ComponentProps<"legend"> & { variant?: "legend" | "label" | "caption" }) {
  return (
    <legend
      data-slot="field-legend"
      data-variant={variant}
      className={cn(
        "mb-1.5 font-medium data-[variant=caption]:text-xs data-[variant=caption]:font-semibold data-[variant=caption]:tracking-[.06em] data-[variant=caption]:text-faint-foreground data-[variant=caption]:uppercase data-[variant=label]:text-sm data-[variant=legend]:text-base",
        className,
      )}
      {...props}
    />
  );
}

/** Título curto em caixa-alta de um grupo de controles; `future` marca o que olha para o futuro gerado, `success` e `destructive` o que é ganho e o que é perda. */
function FieldCaption({
  className,
  tone = "default",
  ...props
}: React.ComponentProps<"span"> & { tone?: "default" | "future" | "success" | "destructive" }) {
  return (
    <span
      data-slot="field-caption"
      data-tone={tone}
      className={cn(
        "text-xs font-semibold tracking-[.06em] text-faint-foreground uppercase data-[tone=future]:text-future data-[tone=success]:text-success data-[tone=destructive]:text-destructive",
        className,
      )}
      {...props}
    />
  );
}

function FieldGroup({ className, ...props }: React.ComponentProps<"div">) {
  return (
    <div
      data-slot="field-group"
      className={cn(
        "group/field-group @container/field-group flex w-full flex-col gap-5 data-[slot=checkbox-group]:gap-3 *:data-[slot=field-group]:gap-4",
        className,
      )}
      {...props}
    />
  );
}

const fieldVariants = cva("group/field flex w-full gap-2 data-[invalid=true]:text-destructive", {
  variants: {
    orientation: {
      vertical: "flex-col *:w-full [&>.sr-only]:w-auto",
      horizontal:
        "flex-row items-center has-[>[data-slot=field-content]]:items-start *:data-[slot=field-label]:flex-auto has-[>[data-slot=field-content]]:[&>[role=checkbox],[role=radio]]:mt-px",
      responsive:
        "flex-col *:w-full @md/field-group:flex-row @md/field-group:items-center @md/field-group:*:w-auto @md/field-group:has-[>[data-slot=field-content]]:items-start @md/field-group:*:data-[slot=field-label]:flex-auto [&>.sr-only]:w-auto @md/field-group:has-[>[data-slot=field-content]]:[&>[role=checkbox],[role=radio]]:mt-px",
    },
  },
  defaultVariants: {
    orientation: "vertical",
  },
});

function Field({
  className,
  orientation = "vertical",
  ...props
}: React.ComponentProps<"div"> & VariantProps<typeof fieldVariants>) {
  return (
    <div
      role="group"
      data-slot="field"
      data-orientation={orientation}
      className={cn(fieldVariants({ orientation }), className)}
      {...props}
    />
  );
}

function FieldContent({ className, ...props }: React.ComponentProps<"div">) {
  return (
    <div
      data-slot="field-content"
      className={cn("group/field-content flex flex-1 flex-col gap-0.5 leading-snug", className)}
      {...props}
    />
  );
}

const fieldLabelVariants = cva(
  "group/field-label peer/field-label flex w-fit gap-2 leading-snug group-data-[disabled=true]/field:opacity-50 has-[>[data-slot=field]]:rounded-lg has-[>[data-slot=field]]:border has-[>[data-slot=field]]:not-has-[:disabled,[data-disabled]]:hover:bg-muted/50 has-[>[data-slot=field]]:has-[:focus-visible]:border-ring has-[>[data-slot=field]]:has-[:focus-visible]:ring-3 has-[>[data-slot=field]]:has-[:focus-visible]:ring-ring/50 *:data-[slot=field]:p-2.5 has-[>[data-slot=field]]:w-full has-[>[data-slot=field]]:flex-col",
  {
    variants: {
      variant: {
        // Cartão desabilitado e sem marca: mais escuro, esmaecido e com cursor de bloqueio
        default:
          "has-data-checked:border-primary has-data-checked:bg-primary/5 dark:has-data-checked:border-primary/20 dark:has-data-checked:bg-primary/10 has-[>[data-slot=field]]:not-has-data-checked:has-[:disabled,[data-disabled]]:cursor-not-allowed has-[>[data-slot=field]]:not-has-data-checked:has-[:disabled,[data-disabled]]:bg-muted has-[>[data-slot=field]]:not-has-data-checked:has-[:disabled,[data-disabled]]:*:opacity-60",
        // Opção em cartão na cor da gestora
        fund: "has-[>[data-slot=field]]:rounded-[10px] has-data-checked:border-fund has-data-checked:bg-fund-soft/40 has-data-checked:ring-1 has-data-checked:ring-fund has-[:disabled,[data-disabled]]:bg-subtle",
        // Opção em cartão na cor do banco
        bank: "has-[>[data-slot=field]]:rounded-[10px] has-data-checked:border-expansion-bank has-data-checked:bg-expansion-bank-soft/40 has-data-checked:ring-1 has-data-checked:ring-expansion-bank has-[:disabled,[data-disabled]]:bg-subtle",
        // Opção em cartão na cor da empresa
        company:
          "has-[>[data-slot=field]]:rounded-[10px] has-data-checked:border-expansion-company has-data-checked:bg-expansion-company-soft/40 has-data-checked:ring-1 has-data-checked:ring-expansion-company has-[:disabled,[data-disabled]]:bg-subtle",
      },
    },
    defaultVariants: {
      variant: "default",
    },
  },
);

function FieldLabel({
  className,
  variant = "default",
  ...props
}: React.ComponentProps<typeof Label> & VariantProps<typeof fieldLabelVariants>) {
  return <Label data-slot="field-label" className={cn(fieldLabelVariants({ variant }), className)} {...props} />;
}

function FieldTitle({ className, ...props }: React.ComponentProps<"div">) {
  return (
    <div
      data-slot="field-label"
      className={cn(
        "flex w-fit items-center gap-2 text-sm font-medium group-data-[disabled=true]/field:opacity-50",
        className,
      )}
      {...props}
    />
  );
}

function FieldDescription({ className, ...props }: React.ComponentProps<"p">) {
  return (
    <p
      data-slot="field-description"
      className={cn(
        "text-left text-xs leading-normal font-normal text-muted-foreground group-has-data-horizontal/field:text-balance [[data-variant=legend]+&]:-mt-1.5",
        "last:mt-0 nth-last-2:-mt-1",
        "[&>a]:underline [&>a]:underline-offset-4 [&>a:hover]:text-primary",
        className,
      )}
      {...props}
    />
  );
}

function FieldSeparator({
  children,
  className,
  ...props
}: React.ComponentProps<"div"> & {
  children?: React.ReactNode;
}) {
  return (
    <div
      data-slot="field-separator"
      data-content={!!children}
      className={cn("relative -my-2 h-5 text-sm group-data-[variant=outline]/field-group:-mb-2", className)}
      {...props}
    >
      <Separator className="absolute inset-0 top-1/2" />
      {children && (
        <span
          className="relative mx-auto block w-fit bg-background px-2 text-muted-foreground"
          data-slot="field-separator-content"
        >
          {children}
        </span>
      )}
    </div>
  );
}

function FieldError({
  className,
  children,
  errors,
  ...props
}: React.ComponentProps<"div"> & {
  errors?: Array<{ message?: string } | undefined>;
}) {
  const content = useMemo(() => {
    if (children) {
      return children;
    }

    if (!errors?.length) {
      return null;
    }

    const uniqueErrors = [...new Map(errors.map((error) => [error?.message, error])).values()];

    if (uniqueErrors.length == 1) {
      return uniqueErrors[0]?.message;
    }

    return (
      <ul className="ml-4 flex list-disc flex-col gap-1">
        {uniqueErrors.map((error, index) => error?.message && <li key={index}>{error.message}</li>)}
      </ul>
    );
  }, [children, errors]);

  if (!content) {
    return null;
  }

  return (
    <div
      role="alert"
      data-slot="field-error"
      className={cn(
        "flex items-center gap-1.5 text-xs font-normal text-destructive [&>svg]:size-3.5 [&>svg]:shrink-0",
        className,
      )}
      {...props}
    >
      <TriangleAlert aria-hidden="true" />
      <span>{content}</span>
    </div>
  );
}

export {
  Field,
  FieldLabel,
  FieldDescription,
  FieldCaption,
  FieldError,
  FieldGroup,
  FieldLegend,
  FieldSeparator,
  FieldSet,
  FieldContent,
  FieldTitle,
};
