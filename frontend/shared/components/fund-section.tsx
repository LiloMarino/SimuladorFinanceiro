import type { ReactNode } from "react";
import { Card, CardAction, CardContent, CardDescription, CardHeader, CardTitle } from "@/shared/components/ui/card";

type FundSectionProps = {
  title: ReactNode;
  /** A frase embaixo do título */
  description?: ReactNode;
  /** O que fica à direita do título: um botão, uma legenda */
  action?: ReactNode;
  children: ReactNode;
  className?: string;
};

/** O cartão de uma seção da página da gestora: título, frase e ação opcionais e o conteúdo. */
export function FundSection({ title, description, action, children, className }: FundSectionProps) {
  return (
    <Card {...(className ? { className } : {})}>
      <CardHeader>
        <CardTitle>{title}</CardTitle>
        {description && <CardDescription>{description}</CardDescription>}
        {action && <CardAction>{action}</CardAction>}
      </CardHeader>
      <CardContent>{children}</CardContent>
    </Card>
  );
}
