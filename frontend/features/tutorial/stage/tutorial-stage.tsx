import { useLayoutEffect, useRef, useState, type ReactNode } from "react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { AuthContext, type AuthContextValue } from "@/shared/context/auth/AuthContext";
import { PatternCatalogContext } from "@/shared/context/pattern-catalog";
import { RealtimeContext } from "@/shared/context/realtime";
import { SimulationContext } from "@/shared/context/simulation";
import { BaseSubscriberRealtime } from "@/shared/lib/realtime/BaseSubscriberRealtime";
import { queryClient as appQueryClient } from "@/shared/lib/queryClient";
import { queryKeys } from "@/shared/lib/queryKeys";
import type { MyStrategy } from "@/types";
import { installStageFetch } from "./stage-fetch";
import { StageContext } from "./stage-context";

/** Subscriber do palco: não escuta nada, porque os dados do exemplo não mudam sozinhos. */
class SilentSubscriber extends BaseSubscriberRealtime {
  connect() {}
  send() {}
  protected async updateBackendSubscription() {}
}

const subscriber = new SilentSubscriber();
const realtime = { subscriber, connected: false };

const auth: AuthContextValue = {
  session: null,
  user: { id: 0, client_id: "00000000-0000-0000-0000-000000000000", nickname: "Lilo" },
  logout: async () => {},
  deleteAccount: async () => {},
  loading: false,
  entryError: null,
};

const simulation = { simulation: null, simulationActive: true, loading: false, failed: false, retry: () => {} };

/** O palco não abre o catálogo de padrões: o gráfico do exemplo só precisa do contexto para montar. */
const patternCatalog = { open: () => {} };

const manualStrategy: MyStrategy = { active: null, error: null, resumed: false, open_orders: 0, panel: null };

/** Cache próprio do palco: tudo que a cena lê já vem semeado, e nada é buscado de novo. */
function createStageClient(seed?: (client: QueryClient) => void) {
  const client = new QueryClient({
    defaultOptions: { queries: { staleTime: Infinity, retry: false, refetchOnWindowFocus: false } },
  });
  client.setQueryData(queryKeys.myStrategyOf("personal"), manualStrategy);
  seed?.(client);
  return client;
}

/**
 * Palco da ilustração: os componentes reais do app, com dados fixos e sem interação, em tamanho real.
 * O roteador é o do app (o portal da janela preserva o contexto): links e linhas clicáveis só não são acionados.
 */
export function TutorialStage({ children, seed }: { children: ReactNode; seed?: (client: QueryClient) => void }) {
  const root = useRef<HTMLDivElement>(null);
  const [client] = useState(() => createStageClient(seed));

  // As chamadas do exemplo (prévia da ordem, simulação do empréstimo, cotações da renda fixa) são respondidas
  // pelo interceptador, que vale enquanto o palco existe. Ele entra antes dos efeitos dos filhos, que já pedem
  // esses dados ao montar. A renda fixa lê e escreve só no cache do palco.
  useLayoutEffect(() => {
    const restore = installStageFetch();
    return () => {
      restore();
      // Prévias e ordens do ativo de exemplo não ficam na boleta real que está atrás da janela
      void appQueryClient.invalidateQueries({
        predicate: ({ queryKey }) =>
          queryKey[0] === "variable-income" && ["order-preview", "orders"].includes(String(queryKey[2])),
      });
    };
  }, []);

  return (
    <div ref={root} inert aria-hidden className="absolute inset-0 overflow-hidden select-none">
      <QueryClientProvider client={client}>
        <AuthContext.Provider value={auth}>
          <RealtimeContext.Provider value={realtime}>
            <SimulationContext.Provider value={simulation}>
              <PatternCatalogContext.Provider value={patternCatalog}>
                <StageContext.Provider value={{ root }}>{children}</StageContext.Provider>
              </PatternCatalogContext.Provider>
            </SimulationContext.Provider>
          </RealtimeContext.Provider>
        </AuthContext.Provider>
      </QueryClientProvider>
    </div>
  );
}
