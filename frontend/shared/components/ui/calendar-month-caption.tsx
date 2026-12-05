import { addMonths } from "date-fns";
import { useDayPicker, type MonthCaptionProps } from "react-day-picker";
import { OptionSelect } from "@/shared/components/option-select";
import { clampMonth, monthChoices, monthName, yearChoices } from "./calendar-caption";
import { CALENDAR_END_YEAR, CALENDAR_START_YEAR } from "@/shared/lib/utils/date-field";

/** Cabeçalho do mês do calendário: mês e ano são listas do design system que abrem com um clique. */
export function CalendarMonthCaption({
  calendarMonth,
  displayIndex,
  children: _defaultLabel,
  ...divProps
}: MonthCaptionProps) {
  const { goToMonth, dayPickerProps } = useDayPicker();
  const start = dayPickerProps.startMonth ?? new Date(CALENDAR_START_YEAR, 0);
  const end = dayPickerProps.endMonth ?? new Date(CALENDAR_END_YEAR, 11);
  const shown = calendarMonth.date;
  const disabled = Boolean(dayPickerProps.disableNavigation);

  // O mês escolhido vira o primeiro da grade: com mais de um mês à vista, este fica no lugar dele
  const go = (year: number, month: number) =>
    goToMonth(addMonths(clampMonth(new Date(year, month), start, end), -displayIndex));

  return (
    <div {...divProps}>
      <OptionSelect
        aria-label="Mês"
        options={monthChoices(shown.getFullYear(), start, end)}
        value={String(shown.getMonth())}
        onChange={(month) => go(shown.getFullYear(), Number(month))}
        disabled={disabled}
        searchPlaceholder="Buscar mês"
        emptyText="Nenhum mês com esse nome."
      />
      <OptionSelect
        aria-label="Ano"
        options={yearChoices(start, end)}
        value={String(shown.getFullYear())}
        onChange={(year) => go(Number(year), shown.getMonth())}
        disabled={disabled}
        searchPlaceholder="Buscar ano"
        emptyText="Nenhum ano com esse número."
      />
      <span role="status" aria-live="polite" className="sr-only">
        {monthName(shown.getMonth())} de {shown.getFullYear()}
      </span>
    </div>
  );
}
