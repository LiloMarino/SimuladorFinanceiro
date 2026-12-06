import { Badge } from "@/shared/components/ui/badge";
import type { ticketBadgesOf } from "../lib/order-ticket-reading";

/** Os selos do cabeçalho da boleta: o nome que o mercado dá à ordem montada. */
export function TicketBadges({ badges }: { badges: ReturnType<typeof ticketBadgesOf> }) {
  return badges.map(({ label, variant }) => (
    <Badge key={label} variant={variant}>
      {label}
    </Badge>
  ));
}
