import type { Changelog, ReleaseNotes } from "@/types";

export const installedRelease = ({ installed_version, releases }: Changelog) =>
  releases.find((release) => release.version === installed_version);

/** A versão que a faixa anuncia: a instalada, com seção no changelog e ainda não vista neste navegador. */
export function unseenRelease(changelog: Changelog | undefined, seenVersion: string | null) {
  if (!changelog || changelog.installed_version === seenVersion) return undefined;
  return installedRelease(changelog);
}

export const releaseTitle = ({ version, name }: ReleaseNotes) => (name ? `${version} ${name}` : version);

export const itemCountLabel = (count: number) => `${count} ${count === 1 ? "item" : "itens"}`;

export type TextPart = { kind: "text" | "code" | "bold"; text: string };

/** Separa os trechos entre crases e entre asteriscos duplos, já sem as marcas. */
export function splitInlineMarks(text: string): TextPart[] {
  return text
    .split(/(`[^`]+`|\*\*[^*]+\*\*)/)
    .filter(Boolean)
    .map((part) => {
      if (part.length > 2 && part.startsWith("`") && part.endsWith("`")) {
        return { kind: "code", text: part.slice(1, -1) };
      }
      if (part.length > 4 && part.startsWith("**") && part.endsWith("**")) {
        return { kind: "bold", text: part.slice(2, -2) };
      }
      return { kind: "text", text: part };
    });
}
