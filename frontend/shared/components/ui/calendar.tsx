import * as React from "react";
import { ChevronLeftIcon, ChevronRightIcon } from "lucide-react";
import { DayPicker, getDefaultClassNames } from "react-day-picker";
import { ptBR } from "react-day-picker/locale";
import { CalendarMonthCaption } from "@/shared/components/ui/calendar-month-caption";
import { cn } from "@/shared/lib/utils";
import { buttonVariants } from "@/shared/components/ui/variants/buttonVariants";

function Calendar({
  className,
  classNames,
  showOutsideDays = true,
  modifiersClassNames,
  ...props
}: React.ComponentProps<typeof DayPicker>) {
  const defaultClassNames = getDefaultClassNames();

  return (
    <DayPicker
      locale={ptBR}
      showOutsideDays={showOutsideDays}
      className={cn("p-1", className)}
      classNames={{
        root: cn("w-fit", defaultClassNames.root),
        months: cn("relative flex flex-col gap-4", defaultClassNames.months),
        month: cn("flex w-full flex-col gap-3", defaultClassNames.month),
        nav: cn(
          "pointer-events-none absolute inset-x-0 top-0 z-10 flex h-8 items-center justify-between",
          defaultClassNames.nav,
        ),
        button_previous: cn(
          buttonVariants({ variant: "ghost", size: "icon-sm" }),
          "pointer-events-auto select-none aria-disabled:opacity-50",
          defaultClassNames.button_previous,
        ),
        button_next: cn(
          buttonVariants({ variant: "ghost", size: "icon-sm" }),
          "pointer-events-auto select-none aria-disabled:opacity-50",
          defaultClassNames.button_next,
        ),
        month_caption: cn("flex items-center justify-center gap-1.5 px-9", defaultClassNames.month_caption),
        month_grid: cn("w-full border-collapse", defaultClassNames.month_grid),
        weekdays: cn("flex", defaultClassNames.weekdays),
        weekday: cn("flex-1 text-[0.8rem] font-medium text-muted-foreground select-none", defaultClassNames.weekday),
        week: cn("mt-1 flex w-full", defaultClassNames.week),
        day: cn("group/day relative aspect-square size-9 p-0 text-center select-none", defaultClassNames.day),
        day_button: cn(
          buttonVariants({ variant: "ghost", size: "icon-sm" }),
          "size-9 font-normal group-data-[selected=true]/day:bg-primary group-data-[selected=true]/day:text-primary-foreground group-data-[selected=true]/day:hover:bg-primary-hover",
          defaultClassNames.day_button,
        ),
        today: cn(
          "[&_button]:font-semibold [&_button]:ring-[1.5px] [&_button]:ring-foreground [&_button]:ring-inset",
          defaultClassNames.today,
        ),
        outside: cn("text-muted-foreground aria-selected:text-muted-foreground", defaultClassNames.outside),
        disabled: cn("text-muted-foreground opacity-50", defaultClassNames.disabled),
        hidden: cn("invisible", defaultClassNames.hidden),
        ...classNames,
      }}
      modifiersClassNames={{
        // Depois do último dia com dado, real ou gerado
        no_data: "rounded-lg bg-muted text-faint-foreground",
        // Futuro gerado: dias sem dado real, com um ponto embaixo
        future:
          "rounded-lg bg-future-soft text-future-foreground after:absolute after:bottom-1 after:left-1/2 after:size-1 after:-translate-x-1/2 after:rounded-full after:bg-future data-[selected=true]:after:bg-primary-foreground",
        // Período da partida: faixa contínua entre o início e o fim, azul no dado real e violeta no futuro
        period: "rounded-none bg-real-range text-info",
        period_future:
          "rounded-none bg-future-range text-future-foreground after:absolute after:bottom-1 after:left-1/2 after:size-1 after:-translate-x-1/2 after:rounded-full after:bg-future data-[selected=true]:after:bg-primary-foreground",
        period_start: "rounded-l-lg",
        period_end: "rounded-r-lg",
        ...modifiersClassNames,
      }}
      components={{
        MonthCaption: CalendarMonthCaption,
        Chevron: ({ className: chevronClassName, orientation, ...chevronProps }) => {
          const Icon = orientation === "left" ? ChevronLeftIcon : ChevronRightIcon;
          return <Icon className={cn("size-4", chevronClassName)} {...chevronProps} />;
        },
      }}
      {...props}
    />
  );
}

export { Calendar };
