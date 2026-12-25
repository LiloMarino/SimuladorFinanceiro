import { describe, expect, it } from "vitest";
import { groups, groupTopics, posterBeat, topicList, type Topic } from "./topics";

const topics = topicList.map((topic) => [topic.id, topic] as const);

describe("linha do tempo dos tópicos", () => {
  it.each(topics)("%s tem trechos crescentes dentro da duração", (_, topic) => {
    const starts = topic.beats.map((beat) => beat.start);

    expect(starts[0]).toBe(0);
    expect(starts).toEqual([...starts].sort((a, b) => a - b));
    expect(new Set(starts).size).toBe(starts.length);
    expect(starts.at(-1)).toBeLessThan(topic.duration);
  });

  it.each(topics)("%s tem um passo do texto para cada passo da animação", (_, topic) => {
    const steps = topic.beats.map((beat) => beat.step);

    expect(Math.max(...steps)).toBe(topic.steps.length - 1);
    expect(steps).toEqual([...steps].sort((a, b) => a - b));
    expect(posterBeat(topic)).toBeLessThan(topic.beats.length);
  });

  it.each(topics.filter(([, topic]) => topic.kind === "concept"))(
    "%s mostra o último passo do texto no fim da cena",
    (_, topic) => {
      expect(topic.beats[posterBeat(topic)]?.step).toBe(topic.steps.length - 1);
    },
  );
});

describe("trilhas da lista", () => {
  it.each(topics)("%s aponta para uma trilha da própria área", (_, topic) => {
    const trackIds: readonly string[] = groups[topic.group].tracks.map((track) => track.id);

    expect(trackIds).toContain(topic.track);
  });

  it("agrupa cada tópico sob a trilha dele, na ordem das trilhas da área", () => {
    for (const { key, tracks, topics: inGroup } of groupTopics(topicList)) {
      const order = groups[key].tracks.map((track) => track.id);
      const shown = tracks.map((track) => track.id);

      expect(shown).toEqual(order.filter((id) => shown.includes(id)));
      expect(tracks.flatMap((track) => track.topics.map((topic) => topic.id)).sort()).toEqual(
        inGroup.map((topic) => topic.id).sort(),
      );
    }
  });

  it("reúne as ordens da renda variável no grupo Operações, na ordem de quem aprende", () => {
    const [group] = groupTopics(topicList).filter(({ key }) => key === "variable-income");
    const [operations] = group!.tracks;

    expect(operations?.label).toBe("Operações");
    expect(operations?.topics.map((topic) => topic.title)).toEqual([
      "Ordem a mercado e limitada",
      "Comprar a mercado",
      "Comprar com ordem limitada",
      "Preço médio",
      "IR na venda e isenção",
      "Stop loss",
      "Stop a mercado ou limitada",
      "Alvo e proteção",
    ]);
  });

  it("reúne a alavancagem no grupo Operar alavancado, do conceito à comparação dos jeitos", () => {
    const [group] = groupTopics(topicList).filter(({ key }) => key === "variable-income");
    const leveraged = group!.tracks.find((track) => track.id === "leveraged");

    expect(leveraged?.label).toBe("Operar alavancado");
    expect(leveraged?.topics.map((topic) => topic.id)).toEqual([
      "leverage",
      "margin-buy",
      "short-sell",
      "forced-loss-cut",
      "loan-margin-or-short",
    ]);
  });

  it("reúne as opções e os futuros depois da alavancagem, da compra ao acerto diário", () => {
    const [group] = groupTopics(topicList).filter(({ key }) => key === "variable-income");
    const tracks = group!.tracks.map((track) => track.id);
    const derivatives = group!.tracks.find((track) => track.id === "derivatives");

    expect(tracks.indexOf("derivatives")).toBe(tracks.indexOf("leveraged") + 1);
    expect(derivatives?.label).toBe("Opções e futuros");
    expect(derivatives?.topics.map((topic) => topic.id)).toEqual([
      "call-put",
      "protective-put",
      "write-options",
      "futures-settlement",
    ]);
  });

  it("não lista trilha sem tópico", () => {
    for (const { tracks } of groupTopics(topicList)) {
      for (const track of tracks) expect(track.topics.length).toBeGreaterThan(0);
    }
  });
});

describe("bom e ruim dos conceitos", () => {
  // Siglas e nomes próprios mantêm a maiúscula depois do rótulo
  const capitalizedStarts = ["CDI", "DY", "Selic", "Sharpe"];

  const withVerdict = topicList.flatMap((registered) => {
    const topic: Topic = registered;
    return topic.kind === "concept" && topic.verdict ? [[topic.id, topic.verdict] as const] : [];
  });

  it("cobre os 89 tópicos de conceito que têm o aviso", () => {
    expect(withVerdict).toHaveLength(89);
  });

  it.each(withVerdict)("%s traz bom e ruim em texto que segue o rótulo", (_, verdict) => {
    for (const text of [verdict.good, verdict.bad]) {
      expect(text.trim()).not.toBe("");
      expect(text).not.toMatch(/^(bom|ruim)/i);
      if (!capitalizedStarts.some((start) => text.startsWith(`${start} `) || text.startsWith(`${start}.`))) {
        expect(text[0]).toBe(text[0]?.toLowerCase());
      }
    }
  });
});
