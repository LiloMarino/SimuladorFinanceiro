import { useState } from "react";
import { CreditCard } from "lucide-react";
import { LoanOfferCard } from "@/features/credit/components/loan-offer-card";
import { ReviewLoanDialog } from "@/features/credit/components/review-loan-dialog";
import type { IllustrationProps } from "../lib/topics";
import { fakeLoanQuote } from "../stage/fake-loan-quote";
import { STAGE_CREDIT_OVERVIEW } from "../stage/stage-data";
import { CURSOR_ARRIVAL_MS, Guide, StageToast, TypeInto } from "../stage/stage-kit";
import { StagePiece } from "../stage/stage-piece";
import { TutorialStage } from "../stage/tutorial-stage";
import { useAfter } from "../stage/useAfter";
import {
  AMOUNT,
  AMOUNT_FINDER,
  AMOUNT_TEXT,
  BACK_TERM,
  LOAN_AMOUNT,
  LONG_TERM,
  REVIEW,
  SHORT_TERM,
  SHORTER_TERM,
  SIGNED,
  TARGETS,
  TERM_FINDER,
} from "./take-loan-script";

const CREDIT_PATH = ["Crédito"];
const CURRENT_DATE = "2023-03-14";

const { offer } = STAGE_CREDIT_OVERVIEW;
const quote = fakeLoanQuote(LOAN_AMOUNT, LONG_TERM);

const noop = () => undefined;

/** O cartão "Novo empréstimo": valor, prazo, parcela, juro e o aviso da carteira; depois a revisão do contrato. */
export default function TakeLoanIllustration({ beat, still = false }: IllustrationProps) {
  const target = still ? undefined : TARGETS[beat];
  // O prazo muda quando o cursor chega à marca, como no clique de verdade
  const shortened = useAfter(SHORT_TERM, beat, CURSOR_ARRIVAL_MS);
  const restored = useAfter(BACK_TERM, beat, CURSOR_ARRIVAL_MS);
  const term = (beat === SHORT_TERM && shortened) || (beat === BACK_TERM && !restored) ? SHORTER_TERM : LONG_TERM;

  return (
    <TutorialStage>
      <StagePiece
        active
        path={CREDIT_PATH}
        icon={CreditCard}
        focus={target?.finder ?? null}
        className="w-150 max-w-[calc(100%-2rem)]"
      >
        <LoanOfferCard
          overview={STAGE_CREDIT_OVERVIEW}
          spread={offer.spread ?? "0"}
          annualRate={offer.annual_rate ?? "0"}
          currentDate={CURRENT_DATE}
          payroll={false}
        />
        {beat >= AMOUNT && (
          <TypeInto
            finder={AMOUNT_FINDER}
            text={AMOUNT_TEXT}
            typing={beat === AMOUNT && !still}
            delay={CURSOR_ARRIVAL_MS}
            interval={150}
          />
        )}
        <TypeInto finder={TERM_FINDER} text={String(term)} typing={false} />
        {beat !== REVIEW && <Guide target={target} beat={beat} />}
      </StagePiece>

      {/* Revisão do empréstimo */}
      {beat === REVIEW && <StageReviewDialog />}

      {beat === SIGNED && <StageToast>Empréstimo assinado · R$ 50.000,00 no caixa</StageToast>}
    </TutorialStage>
  );
}

/** A revisão real do empréstimo, aberta numa camada dentro do palco: nada sai da área da cena. */
function StageReviewDialog() {
  const [layer, setLayer] = useState<HTMLDivElement | null>(null);

  return (
    <div ref={setLayer} className="pointer-events-none absolute inset-0 z-40 contain-paint">
      {layer && (
        <ReviewLoanDialog
          open
          onOpenChange={noop}
          quote={quote}
          rating={STAGE_CREDIT_OVERVIEW.rating}
          container={layer}
        />
      )}
    </div>
  );
}
