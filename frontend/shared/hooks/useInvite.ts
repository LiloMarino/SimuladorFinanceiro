import { useState } from "react";
import { toast } from "sonner";
import { useStartTunnel } from "@/shared/hooks/mutations/useStartTunnel";
import { useStopTunnel } from "@/shared/hooks/mutations/useStopTunnel";
import { useTunnelStatus } from "@/shared/hooks/queries/useTunnelStatus";
import { useCan } from "@/shared/hooks/useCan";

/** Os dois links da sala e o que se faz com eles, para a faixa do lobby e o cartão de Configurações. */
export function useInvite() {
  const { data: status } = useTunnelStatus();
  const canOpenTunnel = useCan("OPEN_TUNNEL");
  const start = useStartTunnel();
  const stop = useStopTunnel();
  const [copyFailed, setCopyFailed] = useState(false);

  // O navegador só libera a área de transferência em https (ou localhost)
  const copy = async (link: string) => {
    try {
      await navigator.clipboard.writeText(link);
      setCopyFailed(false);
      toast.success("Link copiado");
    } catch {
      setCopyFailed(true);
    }
  };

  // Copiado à mão, o link precisa do endereço inteiro; fora isso, a tela mostra só o que o distingue
  const display = (link: string) => (copyFailed ? link : link.replace(/^https?:\/\//, ""));

  return {
    status,
    lanUrl: status?.lan_url ?? `http://${window.location.host}`,
    canOpenTunnel,
    copyFailed,
    copy: (link: string) => void copy(link),
    display,
    generate: () => start.mutate(),
    isGenerating: start.isPending,
    turnOff: () => stop.mutate(),
    isTurningOff: stop.isPending,
  };
}
