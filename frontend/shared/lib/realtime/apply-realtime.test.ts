import { QueryClient, QueryObserver } from "@tanstack/react-query";
import { describe, expect, it } from "vitest";
import { applyRealtime, applyRealtimeDelta } from "./apply-realtime";

const key = ["dado"];

const observe = (client: QueryClient, queryFn: () => Promise<unknown>) => {
  const observer = new QueryObserver(client, { queryKey: key, queryFn, staleTime: Infinity });
  return observer.subscribe(() => {});
};

const settle = () => new Promise((resolve) => setTimeout(resolve, 0));

describe("aplicação dos avisos do websocket", () => {
  it("o aviso vale mais que a leitura que saiu antes dele", async () => {
    const client = new QueryClient();
    client.setQueryData(key, "antigo");
    let release: (value: string) => void = () => {};
    const stop = observe(
      client,
      () =>
        new Promise<string>((resolve) => {
          release = resolve;
        }),
    );
    void client.invalidateQueries({ queryKey: key });
    await applyRealtime(client, key, "do aviso");
    release("da leitura");
    await settle();
    expect(client.getQueryData(key)).toBe("do aviso");
    stop();
  });

  it("acrescenta ao dado que a tela já tem", async () => {
    const client = new QueryClient();
    client.setQueryData(key, [1, 2]);
    await applyRealtimeDelta<number[]>(client, key, (current) => [...current, 3]);
    expect(client.getQueryData(key)).toEqual([1, 2, 3]);
  });

  it("lê de novo quando o aviso não encaixa no que a tela tem", async () => {
    const client = new QueryClient();
    client.setQueryData(key, [1]);
    const stop = observe(client, async () => [1, 2, 3, 4]);
    await applyRealtimeDelta<number[]>(client, key, () => null);
    await settle();
    expect(client.getQueryData(key)).toEqual([1, 2, 3, 4]);
    stop();
  });

  it("sem dado base e sem leitura em voo, o aviso é ignorado", async () => {
    const client = new QueryClient();
    await applyRealtimeDelta<number[]>(client, key, (current) => [...current, 3]);
    expect(client.getQueryData(key)).toBeUndefined();
  });

  /** Uma leitura que só termina quando o teste manda, e quantas saíram até aqui. */
  const heldReads = () => {
    const releases: ((value: number[]) => void)[] = [];
    const queryFn = () => new Promise<number[]>((resolve) => releases.push(resolve));
    return { releases, queryFn };
  };

  /** Acrescenta o ponto da vez; `null` se falta um ponto no meio. */
  const append = (point: number) => (current: number[]) => {
    const last = current.at(-1) ?? 0;
    if (point <= last) return current;
    return point === last + 1 ? [...current, point] : null;
  };

  it("os avisos que chegam durante a primeira leitura entram sobre a resposta dela, sem reiniciá-la", async () => {
    const client = new QueryClient();
    const { releases, queryFn } = heldReads();
    const stop = observe(client, queryFn);
    for (const point of [2, 3, 4]) void applyRealtimeDelta<number[]>(client, key, append(point));
    await settle();
    expect(releases).toHaveLength(1);

    releases[0]?.([1, 2]);
    await settle();
    expect(client.getQueryData(key)).toEqual([1, 2, 3, 4]);
    expect(releases).toHaveLength(1);
    stop();
  });

  it("lê uma vez mais quando a resposta não alcança o primeiro aviso", async () => {
    const client = new QueryClient();
    const { releases, queryFn } = heldReads();
    const stop = observe(client, queryFn);
    void applyRealtimeDelta<number[]>(client, key, append(4));
    releases[0]?.([1, 2]);
    await settle();
    expect(releases).toHaveLength(2);

    void applyRealtimeDelta<number[]>(client, key, append(5));
    releases[1]?.([1, 2, 3, 4]);
    await settle();
    expect(client.getQueryData(key)).toEqual([1, 2, 3, 4, 5]);
    expect(releases).toHaveLength(2);
    stop();
  });

  it("a releitura de uma lacuna termina com os pregões andando", async () => {
    const client = new QueryClient();
    client.setQueryData(key, [1]);
    const { releases, queryFn } = heldReads();
    const stop = observe(client, queryFn);
    for (const point of [3, 4, 5]) void applyRealtimeDelta<number[]>(client, key, append(point));
    await settle();
    expect(releases).toHaveLength(1);

    releases[0]?.([1, 2, 3]);
    await settle();
    expect(client.getQueryData(key)).toEqual([1, 2, 3, 4, 5]);
    stop();
  });

  it("com dado na tela e releitura em voo, o aviso aparece na hora e continua valendo depois da resposta", async () => {
    const client = new QueryClient();
    client.setQueryData(key, [1, 2]);
    const { releases, queryFn } = heldReads();
    const stop = observe(client, queryFn);
    void client.invalidateQueries({ queryKey: key });
    void applyRealtimeDelta<number[]>(client, key, append(3));
    expect(client.getQueryData(key)).toEqual([1, 2, 3]);

    releases[0]?.([1, 2]);
    await settle();
    expect(client.getQueryData(key)).toEqual([1, 2, 3]);
    stop();
  });

  it("a leitura que falha solta a fila, e o aviso seguinte é ignorado", async () => {
    const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    const stop = observe(client, () => Promise.reject(new Error("sem conexão")));
    void applyRealtimeDelta<number[]>(client, key, append(2));
    await settle();
    await applyRealtimeDelta<number[]>(client, key, append(3));
    expect(client.getQueryData(key)).toBeUndefined();
    stop();
  });
});
