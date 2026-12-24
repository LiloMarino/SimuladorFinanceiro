import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { Info, Medal, Search, TrendingUp, X } from "lucide-react";
import { ErrorState } from "@/shared/components/error-state";
import { Alert, AlertAction, AlertDescription, AlertTitle } from "@/shared/components/ui/alert";
import { Button } from "@/shared/components/ui/button";
import { InputGroup, InputGroupAddon, InputGroupInput } from "@/shared/components/ui/input-group";
import { Kbd } from "@/shared/components/ui/kbd";
import { Switch } from "@/shared/components/ui/switch";
import type ApiError from "@/shared/lib/models/ApiError";
import type { Achievement, AchievementCode } from "@/types";
import { achievementRowId } from "../lib/format";
import { buildSections, matchesSearch } from "../lib/sections";
import { AchievementSectionCard } from "./achievement-section";
import { AchievementsListSkeleton } from "./achievements-skeleton";

type AchievementsListProps = {
  /** Ausente enquanto a lista carrega ou quando ela falhou */
  achievements?: Achievement[] | undefined;
  error?: ApiError | null | undefined;
  onRetry: () => void;
  /** Nick do host, quando quem vê a tela é convidado na sala dele */
  guestOf?: string | undefined;
  /** A partida em andamento: só nela há para onde levar o primeiro passo e o fechamento ainda não existe */
  simulationActive: boolean;
  /** Conquistas do aviso que levou até aqui: a lista as marca e rola até a primeira */
  highlightCodes?: AchievementCode[] | undefined;
};

// Atalho que leva o foco à busca, de qualquer ponto da tela
const SEARCH_SHORTCUT = "/";

/** Busca, interruptor das desbloqueadas e uma seção por categoria. */
export function AchievementsList({
  achievements,
  error,
  onRetry,
  guestOf,
  simulationActive,
  highlightCodes,
}: AchievementsListProps) {
  const [search, setSearch] = useState("");
  const [hideUnlocked, setHideUnlocked] = useState(false);
  const [noticeClosed, setNoticeClosed] = useState(false);
  const searchRef = useRef<HTMLInputElement>(null);

  const all = achievements ?? [];
  const sections = buildSections(all);
  const visible = (a: Achievement) => matchesSearch(a, search) && !(hideUnlocked && a.unlock);
  const shownSections = sections
    .map((section) => ({ section, rows: section.all.filter(visible) }))
    .filter(({ rows }) => rows.length > 0);
  const shownCount = shownSections.reduce((sum, { rows }) => sum + rows.length, 0);
  const filtering = search.trim() !== "" || hideUnlocked;
  const nothingUnlockedYet = achievements !== undefined && !all.some((a) => a.unlock);
  const highlighted = new Set(highlightCodes);
  // A primeira conquista marcada, na ordem em que a tela a mostra
  const scrollTarget = shownSections.flatMap(({ rows }) => rows).find((a) => highlighted.has(a.code))?.code;

  // A lista carregada leva a primeira conquista marcada ao centro da tela
  useEffect(() => {
    if (scrollTarget) document.getElementById(achievementRowId(scrollTarget))?.scrollIntoView({ block: "center" });
  }, [scrollTarget]);

  // A tecla "/" foca a busca, exceto quando o foco já está num campo de texto
  useEffect(() => {
    const onKeyDown = (event: KeyboardEvent) => {
      const target = event.target as HTMLElement;
      if (event.key !== SEARCH_SHORTCUT || target.closest("input, textarea, [contenteditable]")) return;
      event.preventDefault();
      searchRef.current?.focus();
    };
    document.addEventListener("keydown", onKeyDown);
    return () => document.removeEventListener("keydown", onKeyDown);
  }, []);

  return (
    <div className="grid gap-4">
      {/* Aviso do convidado */}
      {guestOf && !noticeClosed && (
        <Alert variant="info">
          <Info />
          <AlertTitle>Estas são as suas conquistas na sala de {guestOf}</AlertTitle>
          <AlertDescription>
            Elas ficam salvas no computador de quem hospeda. As que você tem na sua própria sala não aparecem aqui, e as
            daqui não vão para lá.
          </AlertDescription>
          <AlertAction>
            <Button variant="outline" size="sm" aria-label="Fechar" onClick={() => setNoticeClosed(true)}>
              <X />
            </Button>
          </AlertAction>
        </Alert>
      )}

      {/* Busca à esquerda; interruptor e contagem à direita */}
      <div className="flex flex-wrap items-center gap-x-5 gap-y-2.5">
        <InputGroup className="w-75">
          <InputGroupAddon>
            <Search />
          </InputGroupAddon>
          <InputGroupInput
            ref={searchRef}
            value={search}
            disabled={achievements === undefined}
            onChange={(e) => setSearch(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Escape") setSearch("");
            }}
            placeholder="Buscar conquista"
            aria-label="Buscar conquista"
          />
          <InputGroupAddon align="inline-end">
            <Kbd>{SEARCH_SHORTCUT}</Kbd>
          </InputGroupAddon>
        </InputGroup>
        <div className="ml-auto flex items-center gap-5">
          <label className="flex items-center gap-2 text-[13px] text-muted-foreground">
            <Switch
              size="sm"
              checked={hideUnlocked}
              disabled={achievements === undefined}
              onCheckedChange={setHideUnlocked}
            />
            Esconder desbloqueadas
          </label>
          {achievements && (
            <span className="font-mono text-xs text-muted-foreground tabular-nums">
              {filtering ? shownCount : all.length} de {all.length}
            </span>
          )}
        </div>
      </div>

      {error && achievements === undefined ? (
        <>
          <ErrorState
            title="Não deu para carregar as conquistas"
            description="O servidor do host não respondeu. Suas conquistas continuam salvas; é só a lista que não veio."
            error={error}
            onRetry={onRetry}
          />
          <div className="opacity-50">
            <AchievementsListSkeleton />
          </div>
        </>
      ) : achievements === undefined ? (
        <AchievementsListSkeleton />
      ) : (
        <>
          {nothingUnlockedYet && !filtering && (
            <div className="flex items-center gap-4 rounded-xl border border-border bg-card px-4.5 py-4">
              <span className="inline-flex size-12 shrink-0 items-center justify-center rounded-xl bg-muted text-toast-muted [&>svg]:size-6">
                <Medal />
              </span>
              <div className="grid min-w-0 flex-1 gap-0.5">
                <strong>Nenhuma conquista ainda</strong>
                <span className="text-[13px] text-muted-foreground">
                  A primeira costuma vir da primeira compra. Escolha uma ação em Renda variável e compre qualquer
                  quantidade.
                </span>
              </div>
              {simulationActive && (
                <Button nativeButton={false} render={<Link to="/variable-income" />}>
                  <TrendingUp />
                  Ir para Renda variável
                </Button>
              )}
            </div>
          )}

          {/* Seções */}
          {shownSections.map(({ section, rows }) => (
            <AchievementSectionCard
              key={section.category}
              section={section}
              rows={rows}
              simulationActive={simulationActive}
              highlighted={highlighted}
            />
          ))}

          {/* Nada passou pelo filtro */}
          {shownSections.length === 0 && (
            <div className="grid justify-items-center gap-1.5 rounded-[10px] border border-dashed border-input px-5 py-6.5 text-center">
              <span className="font-semibold">
                {search.trim() ? (
                  <>
                    Nenhuma conquista com “<strong>{search.trim()}</strong>”.
                  </>
                ) : (
                  "Todas as conquistas já estão desbloqueadas."
                )}
              </span>
              <span className="text-[13px] text-muted-foreground">
                {search.trim()
                  ? "A busca olha nome, descrição e categoria. Tente “bilhão” ou o nome de uma categoria."
                  : "Desligue “Esconder desbloqueadas” para vê-las."}
              </span>
              {search.trim() && (
                <Button variant="outline" size="sm" className="mt-1.5" onClick={() => setSearch("")}>
                  Limpar busca
                </Button>
              )}
            </div>
          )}
        </>
      )}
    </div>
  );
}
