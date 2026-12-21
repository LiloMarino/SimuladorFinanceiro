import { Readout } from "./readout";

interface RowData {
  label: string;
  value: string;
  note?: string;
  tone?: "default" | "danger";
  /** Passos em que a linha acende; sem ela, a linha acende no passo de mesmo índice. */
  steps?: readonly number[];
}

/** Uma leitura por linha, empilhadas: cada passo acende as linhas que ele explica. */
export function Rows({ rows, step }: { rows: readonly RowData[]; step: number }) {
  return (
    <div className="grid min-h-0 flex-1 content-center gap-2">
      {rows.map(({ steps, ...row }, index) => (
        <Readout key={row.label} items={[{ ...row, lit: steps ? steps.includes(step) : step === index }]} />
      ))}
    </div>
  );
}
