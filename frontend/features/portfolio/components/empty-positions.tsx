import { Link } from "react-router-dom";
import { Button } from "@/shared/components/ui/button";
import { Empty, EmptyContent, EmptyDescription, EmptyHeader, EmptyTitle } from "@/shared/components/ui/empty";

type EmptyPositionsProps = { title: string; description: string; to: string; action: string };

/** Aba de posições sem nada, com o caminho até onde se compra. */
export function EmptyPositions({ title, description, to, action }: EmptyPositionsProps) {
  return (
    <Empty>
      <EmptyHeader>
        <EmptyTitle>{title}</EmptyTitle>
        <EmptyDescription>{description}</EmptyDescription>
      </EmptyHeader>
      <EmptyContent>
        <Button variant="outline" size="sm" nativeButton={false} render={<Link to={to} />}>
          {action}
        </Button>
      </EmptyContent>
    </Empty>
  );
}
