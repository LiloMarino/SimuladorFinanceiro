import { useActiveAccount } from "@/shared/hooks/useActiveAccount";
import { useAuth } from "@/shared/hooks/useAuth";
import type { BookViewer } from "../lib/order-owner";

/** Quem "você" é no livro: o jogador ou, com uma gestora ativa, a gestora que ele gere. */
export function useBookViewer(): BookViewer {
  const { user } = useAuth();
  const { active } = useActiveAccount();
  return { nickname: user?.nickname, fundName: active?.fund_id != null ? active.name : null };
}
