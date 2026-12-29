import { ArrowRight } from "lucide-react";
import { CreditGradeMark } from "@/shared/components/credit-grade-mark";
import { isDowngrade } from "@/shared/lib/credit";
import { cn } from "@/shared/lib/utils";
import type { CreditGrade } from "@/types";

type CreditGradeChangeProps = {
  before: CreditGrade;
  after: CreditGrade;
  /** A leitura da troca para o leitor de tela: "Nota A na compra, BBB hoje" */
  label?: string;
  /** A dica ao passar o mouse */
  title?: string;
};

/** A nota de antes e a de agora lado a lado, com a seta na cor do sentido; igual, só a de agora. */
export function CreditGradeChange({ before, after, label, title }: CreditGradeChangeProps) {
  if (before === after) return <CreditGradeMark grade={after} size="sm" />;
  return (
    <span
      className="inline-flex items-center gap-1"
      aria-label={label ?? `Nota de ${before} para ${after}`}
      title={title}
    >
      <CreditGradeMark grade={before} size="sm" />
      <ArrowRight
        className={cn("size-3.5", isDowngrade(before, after) ? "text-destructive" : "text-success")}
        aria-hidden
      />
      <CreditGradeMark grade={after} size="sm" />
    </span>
  );
}
