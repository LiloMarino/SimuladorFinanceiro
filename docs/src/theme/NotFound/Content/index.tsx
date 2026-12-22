import { useEffect, type ReactNode } from "react";
import Link from "@docusaurus/Link";
import { useHistory, useLocation } from "@docusaurus/router";
import useBaseUrl from "@docusaurus/useBaseUrl";
import Content from "@theme-original/NotFound/Content";
import type { Props } from "@theme/NotFound/Content";

export default function ContentWrapper(props: Props): ReactNode {
  const history = useHistory();
  const { pathname } = useLocation();
  const apiUrl = useBaseUrl("/api");

  // A referência da API é uma página só: um endereço abaixo dela leva a ela
  useEffect(() => {
    if (pathname.startsWith(`${apiUrl}/`)) history.replace(apiUrl);
  }, [history, pathname, apiUrl]);

  return (
    <>
      <Content {...props} />
      <nav className="not-found-links">
        <Link to="/">Início</Link>
        <Link to="/api">API</Link>
        <Link to="/search">Buscar na documentação</Link>
      </nav>
    </>
  );
}
