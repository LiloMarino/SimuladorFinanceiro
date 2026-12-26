import { useSimulationSettings } from "@/shared/hooks/queries/useSimulationSettings";
import type { Permission } from "@/types";

/** Se o papel de quem está na tela tem a permissão; falso enquanto as configurações não chegam. */
export function useCan(permission: Permission): boolean {
  const { data } = useSimulationSettings();
  return data?.permissions.includes(permission) ?? false;
}
