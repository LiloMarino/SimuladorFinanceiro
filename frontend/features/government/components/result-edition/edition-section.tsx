import type { ReactNode } from "react";
import { Link } from "react-router-dom";
import { Button } from "@/shared/components/ui/button";

type EditionSectionProps = { title: string; action?: ReactNode; children: ReactNode };

/** Um bloco da edição: o título à esquerda e, à direita, o caminho para a tela inteira do assunto. */
export function EditionSection({ title, action, children }: EditionSectionProps) {
  return (
    <div className="min-w-0">
      <div className="mb-2.5 flex items-baseline justify-between gap-3">
        <h3 className="text-sm font-semibold">{title}</h3>
        {action}
      </div>
      {children}
    </div>
  );
}

type EditionLinkProps = { to: string; onClose: () => void; children: ReactNode };

/** Leva à tela do assunto e fecha a edição. */
export function EditionLink({ to, onClose, children }: EditionLinkProps) {
  return (
    <Button
      variant="link"
      size="sm"
      className="-my-1.5"
      nativeButton={false}
      render={<Link to={to} />}
      onClick={onClose}
    >
      {children}
    </Button>
  );
}
