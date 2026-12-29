import { Card } from "@/shared/components/ui/card";
import { Empty, EmptyDescription, EmptyHeader, EmptyTitle } from "@/shared/components/ui/empty";

/** A aba de um tipo que ninguém fundou. */
export function RoomEmpty({ title }: { title: string }) {
  return (
    <Card>
      <Empty variant="dashed">
        <EmptyHeader>
          <EmptyTitle>{title}</EmptyTitle>
          <EmptyDescription>Quem fundar primeiro aparece aqui.</EmptyDescription>
        </EmptyHeader>
      </Empty>
    </Card>
  );
}
