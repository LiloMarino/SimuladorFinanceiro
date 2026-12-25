import { useState } from "react";
import { useChangelog } from "./queries/useChangelog";
import { unseenRelease } from "../lib/news";
import { loadSeenVersion, saveSeenVersion } from "../lib/news-storage";

/** A faixa e o diálogo de novidades do lobby: abrir ou fechar marca a versão instalada como vista. */
export function useLobbyNews() {
  const { data } = useChangelog();
  const [open, setOpen] = useState(false);
  const [seenVersion, setSeenVersion] = useState(loadSeenVersion);

  const markSeen = () => {
    if (!data) return;
    setSeenVersion(data.installed_version);
    saveSeenVersion(data.installed_version);
  };

  return {
    banner: unseenRelease(data, seenVersion),
    open,
    onOpenChange: (next: boolean) => {
      setOpen(next);
      markSeen();
    },
    dismiss: markSeen,
  };
}
