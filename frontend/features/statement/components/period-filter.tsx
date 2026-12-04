import { DateField } from "@/shared/components/date-field";
import { OptionSelect, type SelectOption } from "@/shared/components/option-select";
import { displayMonthName, parseLocalDate } from "@/shared/lib/utils/display";
import type { StatementFacets } from "@/types";
import { monthBounds, monthsBetween, type StatementFilters } from "../lib/statement-filters";
import { FilterBlock } from "./filter-block";

type PeriodFilterProps = {
  filters: StatementFilters;
  /** O primeiro e o último dia do extrato: delimitam os meses da lista */
  range: Pick<StatementFacets, "first_date" | "last_date">;
  onChange: (period: Pick<StatementFilters, "startDate" | "endDate">) => void;
};

const monthLabel = (month: string) => `${displayMonthName(month)} de ${parseLocalDate(month).getFullYear()}`;

/** O período por mês ou por um intervalo de datas do jogo. */
export function PeriodFilter({ filters, range, onChange }: PeriodFilterProps) {
  const months =
    range.first_date && range.last_date ? monthsBetween(range.first_date, range.last_date) : ([] as string[]);
  const options: SelectOption[] = months.map((month) => ({ value: month, label: monthLabel(month) }));
  const chosenMonth =
    months.find((month) => {
      const { start, end } = monthBounds(month);
      return filters.startDate === start && filters.endDate === end;
    }) ?? null;

  return (
    <FilterBlock
      title="Período"
      active={filters.startDate !== "" || filters.endDate !== ""}
      onClear={() => onChange({ startDate: "", endDate: "" })}
    >
      <OptionSelect
        options={options}
        value={chosenMonth}
        placeholder="Escolher um mês"
        aria-label="Mês do extrato"
        className="w-full"
        onChange={(month) => {
          const { start, end } = monthBounds(month);
          onChange({ startDate: start, endDate: end });
        }}
      />
      <div className="grid gap-1.5">
        <label htmlFor="statement-start" className="text-xs text-muted-foreground">
          De
        </label>
        <DateField
          id="statement-start"
          value={filters.startDate}
          onChange={(startDate) => onChange({ startDate, endDate: filters.endDate })}
        />
        <label htmlFor="statement-end" className="text-xs text-muted-foreground">
          Até
        </label>
        <DateField
          id="statement-end"
          value={filters.endDate}
          onChange={(endDate) => onChange({ startDate: filters.startDate, endDate })}
        />
      </div>
    </FilterBlock>
  );
}
