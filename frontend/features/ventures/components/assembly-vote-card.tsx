import type { ReactNode } from "react";
import { Badge } from "@/shared/components/ui/badge";
import { Card, CardAction, CardContent, CardDescription, CardHeader, CardTitle } from "@/shared/components/ui/card";
import { displayDayMonth } from "@/shared/lib/utils/display";
import type { VentureAssemblyStatus } from "../lib/assembly";

type AssemblyVoteCardProps = {
  title: string;
  playerId: number;
  assembly: VentureAssemblyStatus;
  children: ReactNode;
};

/** A votação aberta de uma pauta: quem propôs, até quando, e o que cada tipo põe dentro. */
export function AssemblyVoteCard({ title, playerId, assembly, children }: AssemblyVoteCardProps) {
  const convener = assembly.convener_player_id === playerId ? "você" : assembly.convener_nickname;
  const ends = displayDayMonth(assembly.ends_on);

  return (
    <Card>
      <CardHeader>
        <CardTitle>
          <span className="flex items-center gap-2">
            {title}
            <Badge variant="success" size="tag">
              Aberta
            </Badge>
          </span>
        </CardTitle>
        <CardDescription>
          Proposta por {convener} em {displayDayMonth(assembly.called_on)} · fecha em {ends}, pregão {assembly.session}{" "}
          de {assembly.sessions}
        </CardDescription>
        <CardAction>
          <Badge variant="warning" size="tag">
            Fecha em {ends}
          </Badge>
        </CardAction>
      </CardHeader>
      <CardContent>
        <div className="grid gap-4">{children}</div>
      </CardContent>
    </Card>
  );
}
