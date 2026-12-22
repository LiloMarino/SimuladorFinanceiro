import { useEffect, type ReactNode } from "react";
import DocSidebar from "@theme-original/DocSidebar";
import type { Props } from "@theme/DocSidebar";

export default function DocSidebarWrapper(props: Props): ReactNode {
  // O item da página aberta aparece mesmo quando o menu é mais alto que a janela
  useEffect(() => {
    const frame = requestAnimationFrame(() => {
      const active = [...document.querySelectorAll(".theme-doc-sidebar-menu .menu__link--active")].at(-1);
      const menu = active?.closest("nav.menu");
      if (!active || !menu) return;
      const item = active.getBoundingClientRect();
      const view = menu.getBoundingClientRect();
      if (item.top < view.top || item.bottom > view.bottom) {
        menu.scrollTop += item.top - view.top - view.height / 2;
      }
    });
    return () => cancelAnimationFrame(frame);
  }, [props.path]);

  return <DocSidebar {...props} />;
}
