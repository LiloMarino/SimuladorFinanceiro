import { describe, expect, it } from "vitest";
import { topicList, type HowToTopic } from "./topics";

const howTos = topicList.filter((topic): topic is HowToTopic & (typeof topicList)[number] => topic.kind === "howto");

describe("linha do tempo dos tópicos de como fazer", () => {
  it.each(howTos.map((topic) => [topic.id, topic] as const))(
    "%s tem trechos crescentes dentro da duração",
    (_, topic) => {
      const starts = topic.beats.map((beat) => beat.start);

      expect(starts[0]).toBe(0);
      expect(starts).toEqual([...starts].sort((a, b) => a - b));
      expect(new Set(starts).size).toBe(starts.length);
      expect(starts.at(-1)).toBeLessThan(topic.duration);
    },
  );

  it.each(howTos.map((topic) => [topic.id, topic] as const))(
    "%s tem um passo do texto para cada passo da animação",
    (_, topic) => {
      const steps = topic.beats.map((beat) => beat.step);

      expect(Math.max(...steps)).toBe(topic.steps.length - 1);
      expect(steps).toEqual([...steps].sort((a, b) => a - b));
      expect(topic.poster).toBeLessThan(topic.beats.length);
    },
  );
});
