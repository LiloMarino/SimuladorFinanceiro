import { describe, expect, it } from "vitest";
import type { Changelog, ReleaseNotes } from "@/types";
import { itemCountLabel, releaseTitle, splitInlineMarks, unseenRelease } from "./news";

const release = (version: string, name = ""): ReleaseNotes => ({
  version,
  name,
  released_on: "2026-12-23",
  summary: [],
  notice: "",
  breaking: false,
  groups: [],
});

const changelog: Changelog = {
  installed_version: "5.1.0",
  releases: [release("5.1.0", "Ensino"), release("5.0.0")],
};

describe("faixa de novidades", () => {
  it("aparece sem nada guardado e com uma versão anterior guardada", () => {
    expect(unseenRelease(changelog, null)?.version).toBe("5.1.0");
    expect(unseenRelease(changelog, "5.0.0")?.version).toBe("5.1.0");
  });

  it("some depois de vista", () => {
    expect(unseenRelease(changelog, "5.1.0")).toBeUndefined();
  });

  it("fica de fora sem o dado e quando a versão instalada não tem seção", () => {
    expect(unseenRelease(undefined, null)).toBeUndefined();
    expect(unseenRelease({ ...changelog, installed_version: "5.2.0" }, null)).toBeUndefined();
  });
});

describe("texto das novidades", () => {
  it("o título leva o nome quando a versão tem um", () => {
    expect(releaseTitle(release("5.1.0", "Ensino"))).toBe("5.1.0 Ensino");
    expect(releaseTitle(release("2.3.0"))).toBe("2.3.0");
  });

  it("a contagem concorda com o número", () => {
    expect(itemCountLabel(1)).toBe("1 item");
    expect(itemCountLabel(37)).toBe("37 itens");
  });

  it("separa o código entre crases e o negrito", () => {
    expect(splitInlineMarks("O `config.toml` **continua** valendo.")).toEqual([
      { kind: "text", text: "O " },
      { kind: "code", text: "config.toml" },
      { kind: "text", text: " " },
      { kind: "bold", text: "continua" },
      { kind: "text", text: " valendo." },
    ]);
  });

  it("uma crase sem par fica como texto", () => {
    expect(splitInlineMarks("a ` solta")).toEqual([{ kind: "text", text: "a ` solta" }]);
  });
});
