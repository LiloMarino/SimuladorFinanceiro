import { Briefcase, Gavel, Handshake, Newspaper, Scale, TrendingUp, type LucideIcon } from "lucide-react";
import type { ReactNode } from "react";
import { Button } from "@/shared/components/ui/button";
import {
  Dialog,
  DialogBody,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/shared/components/ui/dialog";
import { cn } from "@/shared/lib/utils";
import type { BaseDeal, CongressBase, Ministry } from "@/types";
import { useDismissMinister } from "../hooks/mutations/useDismissMinister";
import { useResignMinistry } from "../hooks/mutations/useResignMinistry";
import { groupsLabel } from "../lib/base";
import { MINISTRY, ministryProposes } from "../lib/ministry";

type MinistryExitDialogProps = {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  base: CongressBase;
  /** O acordo que leva a pasta */
  deal: BaseDeal;
  ministry: Ministry;
  /** Quem tira a pasta: o presidente demite; o ministro entrega o cargo */
  side: "government" | "ally";
};

type Line = { icon: LucideIcon; bad: boolean; text: ReactNode };

/** A pasta volta ao presidente e o acordo de base segue: o diálogo mostra o que muda antes do clique. */
export function MinistryExitDialog({ open, onOpenChange, base, deal, ministry, side }: MinistryExitDialogProps) {
  const dismiss = useDismissMinister();
  const resign = useResignMinistry();
  const pending = dismiss.isPending || resign.isPending;
  const government = side === "government";
  const { title } = MINISTRY[ministry];
  const proposes = ministryProposes(ministry);
  const done = { onSuccess: () => onOpenChange(false) };

  const stays: Line = {
    icon: Handshake,
    bad: false,
    text: `O ${deal.abbr} continua na base, com as ${deal.seats} cadeiras e a emenda.`,
  };
  const newspaper: Line = { icon: Newspaper, bad: false, text: "A saída do ministro sai no jornal." };
  const lines: Line[] = government
    ? [
        { icon: Briefcase, bad: false, text: `Só você volta a propor ${proposes}.` },
        stays,
        {
          icon: TrendingUp,
          bad: true,
          text: (
            <>
              {groupsLabel(deal.ally_groups)}, os grupos do {deal.abbr}, somam <b className="text-destructive">+4</b> de
              rejeição ao {base.governing_abbr ?? "governo"}. Ela só cai com reparação.
            </>
          ),
        },
        { icon: Gavel, bad: false, text: "O que o ministro já pôs na fila segue para o voto; você pode retirar." },
        newspaper,
      ]
    : [
        { icon: Briefcase, bad: false, text: `O presidente volta a propor ${proposes}.` },
        stays,
        { icon: Scale, bad: false, text: "Ninguém soma rejeição." },
        {
          icon: TrendingUp,
          bad: true,
          text: "O seu partido deixa de somar os pontos do ministério já no fechamento deste mês.",
        },
        newspaper,
      ];

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-110">
        <DialogHeader variant="divided">
          <DialogTitle>{government ? `Demitir o ministro do ${deal.abbr}?` : "Entregar o cargo?"}</DialogTitle>
          <DialogDescription>{title}</DialogDescription>
        </DialogHeader>

        <DialogBody>
          <ul className="grid text-[13px]">
            {lines.map((line, index) => (
              <li key={index} className="flex items-start gap-2.5 py-2">
                <line.icon className={cn("mt-0.5 size-4 shrink-0", line.bad && "text-destructive")} />
                <span>{line.text}</span>
              </li>
            ))}
          </ul>
        </DialogBody>

        <DialogFooter variant="divided" className="sm:justify-end">
          <Button variant="outline" disabled={pending} onClick={() => onOpenChange(false)}>
            {government ? "Manter o ministro" : "Ficar no cargo"}
          </Button>
          <Button
            variant="destructive"
            disabled={pending}
            onClick={() => (government ? dismiss.mutate(deal.id, done) : resign.mutate(undefined, done))}
          >
            {government ? "Demitir ministro" : "Entregar o cargo"}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
