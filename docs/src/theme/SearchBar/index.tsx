import { useEffect, useId, useRef, useState, type KeyboardEvent, type ReactNode } from "react";
import Link from "@docusaurus/Link";
import { useActivePlugin, useActiveVersion, useLatestVersion } from "@docusaurus/plugin-content-docs/client";
import { useHistory } from "@docusaurus/router";
import useDocusaurusContext from "@docusaurus/useDocusaurusContext";
import useIsBrowser from "@docusaurus/useIsBrowser";
import {
  fetchIndexesByWorker,
  searchByWorker,
} from "@easyops-cn/docusaurus-search-local/dist/client/client/theme/searchByWorker";
import clsx from "clsx";
import { groupByPage, type SearchGroup } from "./groups";
import styles from "./styles.module.css";

const LABEL = "Buscar na documentação";
const RESULT_LIMIT = 12;

type Search = { status: "idle" | "loading" | "failed" } | { status: "done"; groups: SearchGroup[] };

export default function SearchBar(): ReactNode {
  const { baseUrl } = useDocusaurusContext().siteConfig;
  const pluginId = useActivePlugin()?.pluginId;
  const latestVersion = useLatestVersion(pluginId);
  const version = useActiveVersion(pluginId) ?? latestVersion;
  // Cada versão da docs tem o próprio índice, na raiz dela
  const versionUrl = version.isLast ? baseUrl : `${version.path}/`;

  const history = useHistory();
  const isBrowser = useIsBrowser();
  const listId = useId();
  const dialogRef = useRef<HTMLDialogElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);
  const lastRequest = useRef(0);
  const [query, setQuery] = useState("");
  const [search, setSearch] = useState<Search>({ status: "idle" });
  const [activeIndex, setActiveIndex] = useState(0);

  const groups = search.status === "done" ? search.groups : [];
  const allResults = new URLSearchParams({ q: query });
  if (versionUrl !== baseUrl) allResults.set("version", versionUrl.slice(baseUrl.length));
  // Os destinos na ordem da tela: é por ela que as setas andam
  const targets = groups.flatMap((group) => [
    ...(group.titleHtml ? [group.url] : []),
    ...group.hits.map((hit) => hit.href),
  ]);
  if (targets.length > 0) targets.push(`${baseUrl}search/?${allResults}`);

  const preload = () => void fetchIndexesByWorker(versionUrl, "").catch(() => undefined);

  const open = () => {
    preload();
    if (!dialogRef.current?.open) dialogRef.current?.showModal();
    inputRef.current?.select();
  };
  const close = () => dialogRef.current?.close();

  const reset = () => {
    lastRequest.current += 1;
    setQuery("");
    setSearch({ status: "idle" });
    setActiveIndex(0);
  };

  // Só a resposta do último texto digitado chega à tela
  const runSearch = async (text: string) => {
    lastRequest.current += 1;
    const request = lastRequest.current;
    setQuery(text);
    if (!text.trim()) {
      setSearch({ status: "idle" });
      return;
    }
    setSearch((current) => (current.status === "done" ? current : { status: "loading" }));
    const next: Search = await searchByWorker(versionUrl, "", text, RESULT_LIMIT).then(
      (results) => ({ status: "done", groups: groupByPage(results) }),
      () => ({ status: "failed" }),
    );
    if (request !== lastRequest.current) return;
    setSearch(next);
    setActiveIndex(0);
  };

  const optionId = (index: number) => `${listId}-${index}`;

  const onInputKeyDown = (event: KeyboardEvent<HTMLInputElement>) => {
    if (targets.length === 0 || event.nativeEvent.isComposing) return;
    if (event.key === "ArrowDown" || event.key === "ArrowUp") {
      event.preventDefault();
      const step = event.key === "ArrowDown" ? 1 : -1;
      const next = (activeIndex + step + targets.length) % targets.length;
      setActiveIndex(next);
      document.getElementById(optionId(next))?.scrollIntoView({ block: "nearest" });
    }
    if (event.key === "Enter") {
      event.preventDefault();
      close();
      history.push(targets[activeIndex]);
    }
  };

  useEffect(() => {
    const onKeyDown = (event: globalThis.KeyboardEvent) => {
      if ((event.ctrlKey || event.metaKey) && !event.shiftKey && !event.altKey && event.key.toLowerCase() === "k") {
        event.preventDefault();
        open();
      }
    };
    document.addEventListener("keydown", onKeyDown);
    return () => document.removeEventListener("keydown", onKeyDown);
  });

  let position = 0;
  const optionProps = () => {
    const index = position++;
    return {
      id: optionId(index),
      to: targets[index],
      role: "option",
      tabIndex: -1,
      "aria-selected": index === activeIndex,
      onMouseMove: () => setActiveIndex(index),
      onClick: close,
    };
  };

  return (
    <div className="navbar__search">
      <button type="button" className={styles.trigger} aria-label={LABEL} onClick={open} onMouseEnter={preload}>
        <SearchIcon />
        <span className={styles.triggerLabel}>{LABEL}</span>
        <kbd>{isBrowser && /Mac|iPhone|iPad/.test(navigator.platform) ? "⌘ K" : "Ctrl K"}</kbd>
      </button>

      <dialog
        ref={dialogRef}
        className={styles.dialog}
        aria-label={LABEL}
        onClose={reset}
        onClick={(event) => event.target === event.currentTarget && close()}
      >
        <div className={styles.field}>
          <SearchIcon />
          <input
            ref={inputRef}
            value={query}
            placeholder={LABEL}
            aria-label={LABEL}
            role="combobox"
            aria-expanded={targets.length > 0}
            aria-controls={listId}
            aria-activedescendant={targets.length > 0 ? optionId(activeIndex) : undefined}
            autoComplete="off"
            spellCheck={false}
            onChange={(event) => void runSearch(event.target.value)}
            onKeyDown={onInputKeyDown}
          />
        </div>

        <div id={listId} role="listbox" aria-label="Resultados" className={styles.results} hidden={targets.length === 0}>
          {groups.map((group) => (
            <div key={group.url} role="group" aria-label={group.title} className={styles.group}>
              {group.titleHtml ? (
                <Link {...optionProps()} className={clsx(styles.option, styles.page)}>
                  <b dangerouslySetInnerHTML={{ __html: group.titleHtml }} />
                  <span>{group.path}</span>
                </Link>
              ) : (
                <div className={styles.page}>
                  <b>{group.title}</b>
                  <span>{group.path}</span>
                </div>
              )}
              {group.hits.map((hit, index) => (
                <Link key={index} {...optionProps()} className={clsx(styles.option, styles.hit)}>
                  {hit.section && <span>{hit.section}</span>}
                  <span className={styles.excerpt} dangerouslySetInnerHTML={{ __html: hit.html }} />
                </Link>
              ))}
            </div>
          ))}
          {targets.length > 0 && (
            <Link {...optionProps()} className={clsx(styles.option, styles.all)}>
              Ver todos os resultados
            </Link>
          )}
        </div>

        <p className={styles.message} role="status">
          {search.status === "loading" && "Buscando…"}
          {search.status === "failed" && "A busca não carregou. Recarregue a página e tente de novo."}
          {search.status === "done" && targets.length === 0 && `Nada encontrado para “${query}”.`}
        </p>

        <footer className={styles.footer}>
          <span>↑ ↓ escolhem</span>
          <span>Enter abre</span>
          <span>Esc fecha</span>
          <span className={styles.version}>Versão: {version.label}</span>
        </footer>
      </dialog>
    </div>
  );
}

function SearchIcon() {
  return (
    <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
      <circle cx="11" cy="11" r="7" />
      <path d="m20 20-4-4" strokeLinecap="round" />
    </svg>
  );
}
