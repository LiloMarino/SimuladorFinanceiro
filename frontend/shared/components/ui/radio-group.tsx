import { Radio as RadioPrimitive } from "@base-ui/react/radio";
import { RadioGroup as RadioGroupPrimitive } from "@base-ui/react/radio-group";
import { cn } from "@/shared/lib/utils";

/** `dense`: opções em cartão, quase coladas. `spacious`: cartões grandes, com respiro entre eles. */
function RadioGroup({
  className,
  dense = false,
  spacious = false,
  ...props
}: RadioGroupPrimitive.Props & { dense?: boolean; spacious?: boolean }) {
  return (
    <RadioGroupPrimitive
      data-slot="radio-group"
      className={cn("grid w-full", dense ? "gap-0.5" : spacious ? "gap-4" : "gap-2", className)}
      {...props}
    />
  );
}

/**
 * `fund`, `government`, `life`, `bank` e `company`: o marcado usa a cor da expansão. `concealed`: o
 * cartão inteiro mostra a escolha, e o círculo fica para o teclado e o leitor de tela.
 */
function RadioGroupItem({
  className,
  variant = "default",
  concealed = false,
  ...props
}: RadioPrimitive.Root.Props & {
  variant?: "default" | "fund" | "government" | "life" | "bank" | "company";
  concealed?: boolean;
}) {
  return (
    <RadioPrimitive.Root
      data-slot="radio-group-item"
      className={cn(
        "group/radio-group-item peer relative flex aspect-square size-4 shrink-0 rounded-full border border-input outline-none group-has-[:focus-visible]/field-label:ring-0 group-has-[:focus-visible]/field-label:not-data-checked:border-input after:absolute after:-inset-x-3 after:-inset-y-2 focus-visible:border-ring focus-visible:ring-3 focus-visible:ring-ring/50 disabled:cursor-not-allowed disabled:opacity-50 aria-invalid:border-destructive aria-invalid:ring-3 aria-invalid:ring-destructive/20 aria-invalid:aria-checked:border-primary dark:bg-input/30 dark:aria-invalid:border-destructive/50 dark:aria-invalid:ring-destructive/40 data-checked:border-primary data-checked:bg-primary data-checked:text-primary-foreground group-has-[:focus-visible]/field-label:data-checked:border-primary dark:data-checked:bg-primary",
        variant === "fund" &&
          "data-checked:border-fund data-checked:bg-fund group-has-[:focus-visible]/field-label:data-checked:border-fund dark:data-checked:bg-fund",
        variant === "government" &&
          "data-checked:border-expansion-government data-checked:bg-expansion-government group-has-[:focus-visible]/field-label:data-checked:border-expansion-government dark:data-checked:bg-expansion-government",
        variant === "life" &&
          "data-checked:border-expansion-life data-checked:bg-expansion-life group-has-[:focus-visible]/field-label:data-checked:border-expansion-life dark:data-checked:bg-expansion-life",
        variant === "bank" &&
          "data-checked:border-expansion-bank data-checked:bg-expansion-bank group-has-[:focus-visible]/field-label:data-checked:border-expansion-bank dark:data-checked:bg-expansion-bank",
        variant === "company" &&
          "data-checked:border-expansion-company data-checked:bg-expansion-company group-has-[:focus-visible]/field-label:data-checked:border-expansion-company dark:data-checked:bg-expansion-company",
        concealed && "sr-only",
        className,
      )}
      {...props}
    >
      <RadioPrimitive.Indicator data-slot="radio-group-indicator" className="flex size-4 items-center justify-center">
        <span className="absolute top-1/2 left-1/2 size-2 -translate-x-1/2 -translate-y-1/2 rounded-full bg-primary-foreground" />
      </RadioPrimitive.Indicator>
    </RadioPrimitive.Root>
  );
}

export { RadioGroup, RadioGroupItem };
