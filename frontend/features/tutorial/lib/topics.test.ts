import { describe, expect, it } from "vitest";
import { groups, groupTopics, posterBeat, topicList } from "./topics";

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

  it("não lista trilha sem tópico", () => {
    for (const { tracks } of groupTopics(topicList)) {
      for (const track of tracks) expect(track.topics.length).toBeGreaterThan(0);
    }
  });
});
