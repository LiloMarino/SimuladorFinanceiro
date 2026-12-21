import { useSyncExternalStore } from "react";
import { notifyManager } from "@tanstack/react-query";
import { queryClient } from "@/shared/lib/queryClient";
import { queryKeys } from "@/shared/lib/queryKeys";
import { setGuidedTransport } from "@/shared/lib/guided-transport";
import type { GuidedTutorialMeta } from "../scripts";
import { markCompleted } from "./completed";
import { resetHighlight } from "./guided-highlight";
import { GuidedEngine, type GuidedSnapshot } from "./guided-engine";
import type { GuidedScript } from "./script-types";

export type GuidedSession = { meta: GuidedTutorialMeta; script: GuidedScript; engine: GuidedEngine };

let session: GuidedSession | null = null;
let stopWatching: (() => void) | null = null;
const listeners = new Set<() => void>();

const notify = () => listeners.forEach((listener) => listener());

function subscribe(listener: () => void) {
  listeners.add(listener);
  return () => void listeners.delete(listener);
}

/** Chave do que as telas leem do quadro em cena: muda quando elas precisam reler a API. */
const frameKey = (snapshot: GuidedSnapshot) => `${snapshot.cursor}|${snapshot.step}|${snapshot.speed}`;

/** Baixa o roteiro e liga o transporte guiado: dali em diante a API responde com o quadro em cena. */
export async function startGuided(meta: GuidedTutorialMeta) {
  if (session) return;
  const script = await meta.load();
  const engine = new GuidedEngine(script, endGuided, () => markCompleted(meta.id));
  session = { meta, script, engine };

  // As telas releem a API a cada quadro novo, como numa partida que avança
  let seen = frameKey(engine.getSnapshot());
  stopWatching = engine.subscribe(() => {
    const key = frameKey(engine.getSnapshot());
    if (key === seen) return;
    seen = key;
    void queryClient.invalidateQueries();
  });

  resetHighlight();
  setGuidedTransport(engine);
  notify();
  await queryClient.resetQueries();
}

/** Desliga o tutorial: a API volta a ser a do servidor e o jogador cai onde a partida real o põe. */
export function endGuided() {
  if (!session) return;
  stopWatching?.();
  stopWatching = null;
  session.engine.dispose();
  session = null;
  setGuidedTransport(null);
  // Só a sessão e o status da simulação releem o servidor: com os dois carregando, o guarda tira a
  // tela da partida de cena, e o resto do cache sai sem reler rotas que fora da partida respondem 403.
  // O fim da sessão é avisado na mesma leva das queries, para o guarda já mostrar o carregamento no
  // render em que as telas do tutorial saem
  const rereads = [queryKeys.authSession(), queryKeys.simulationStatus()];
  queryClient.removeQueries({
    predicate: (query) => !rereads.some((key) => key.every((part, index) => query.queryKey[index] === part)),
  });
  for (const queryKey of rereads) void queryClient.resetQueries({ queryKey });
  notifyManager.schedule(notify);
}

/** O tutorial em curso, ou nulo fora dele. */
export function useGuidedSession() {
  return useSyncExternalStore(subscribe, () => session);
}

const noSubscription = () => () => {};

/** O estado do tutorial em curso, ou nulo fora dele. */
export function useGuidedSnapshot() {
  const guided = useGuidedSession();
  return useSyncExternalStore(
    guided ? guided.engine.subscribe : noSubscription,
    () => guided?.engine.getSnapshot() ?? null,
  );
}
