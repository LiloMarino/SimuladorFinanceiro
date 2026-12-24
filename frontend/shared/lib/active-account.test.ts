import { afterEach, describe, expect, it, vi } from "vitest";
import type { FundAccount } from "@/types";
import {
  accountHeaders,
  accountTone,
  accountKey,
  effectiveFundId,
  eventAccountKey,
  getSelectedFundId,
  hasAccountChoice,
  isManagedFundAccount,
  isSovereignAccount,
  resolveActiveAccount,
  selectFund,
  subscribeActiveAccount,
} from "./active-account";

const personal: FundAccount = {
  fund_id: null,
  name: "Conta pessoal",
  ticker: null,
  cash: "1000.00",
  frozen_until: null,
  automatic: false,
  eliminated_on: null,
  eliminated_by_break: false,
  role: null,
};
const aurora: FundAccount = {
  fund_id: 3,
  name: "Aurora Gestão",
  ticker: "AURO11",
  cash: "96300.00",
  frozen_until: null,
  automatic: false,
  eliminated_on: null,
  eliminated_by_break: false,
  role: "manager",
};

const sovereign: FundAccount = {
  fund_id: 0,
  name: "Fundo Soberano",
  ticker: null,
  cash: "25000000000.00",
  frozen_until: null,
  automatic: false,
  eliminated_on: null,
  eliminated_by_break: false,
  role: "president",
};

// Partida própria deste arquivo: o estado do módulo é compartilhado entre os testes
const SIMULATION = 9001;

afterEach(() => {
  selectFund(SIMULATION, null);
  vi.unstubAllGlobals();
});

describe("conta escolhida", () => {
  it("começa na conta pessoal e lembra a gestora escolhida", () => {
    expect(getSelectedFundId(SIMULATION)).toBeNull();
    selectFund(SIMULATION, 3);
    expect(getSelectedFundId(SIMULATION)).toBe(3);
  });

  it("avisa quem acompanha a escolha", () => {
    const listener = vi.fn();
    const stop = subscribeActiveAccount(listener);
    selectFund(SIMULATION, 3);
    stop();
    selectFund(SIMULATION, null);
    expect(listener).toHaveBeenCalledTimes(1);
  });

  it("guarda a escolha no navegador, por partida", () => {
    const store = new Map<string, string>();
    vi.stubGlobal("localStorage", {
      getItem: (key: string) => store.get(key) ?? null,
      setItem: (key: string, value: string) => store.set(key, value),
      removeItem: (key: string) => store.delete(key),
    });
    selectFund(SIMULATION, 3);
    expect(store.get(`active-account:${SIMULATION}`)).toBe("3");
    selectFund(SIMULATION, null);
    expect(store.has(`active-account:${SIMULATION}`)).toBe(false);
  });

  it("a escolha vale mesmo sem armazenamento no navegador", () => {
    vi.stubGlobal("localStorage", {
      getItem: () => {
        throw new Error("bloqueado");
      },
      setItem: () => {
        throw new Error("bloqueado");
      },
      removeItem: () => {
        throw new Error("bloqueado");
      },
    });
    selectFund(SIMULATION, 3);
    expect(getSelectedFundId(SIMULATION)).toBe(3);
  });
});

describe("conta em uso", () => {
  it("é a gestora escolhida enquanto ela está na lista", () => {
    expect(resolveActiveAccount([personal, aurora], 3)).toBe(aurora);
  });

  it("uma gestora que sumiu da lista volta para a pessoal", () => {
    expect(resolveActiveAccount([personal], 3)).toBe(personal);
  });

  it("sem lista não há conta em uso", () => {
    expect(resolveActiveAccount(undefined, 3)).toBeUndefined();
  });
});

describe("cabeçalho da conta", () => {
  it("a conta pessoal não envia cabeçalho", () => {
    expect(accountHeaders(null, [personal, aurora])).toEqual({});
  });

  it("a gestora escolhida vai em X-Account", () => {
    expect(accountHeaders(3, [personal, aurora])).toEqual({ "X-Account": "3" });
  });

  it("antes da lista a escolha lembrada segue valendo", () => {
    expect(accountHeaders(3, undefined)).toEqual({ "X-Account": "3" });
  });

  it("uma gestora fora da lista carregada não é enviada", () => {
    expect(accountHeaders(3, [personal])).toEqual({});
  });
});

describe("chave de cache da carteira", () => {
  it("a conta pessoal é a chave padrão", () => {
    expect(accountKey(null, [personal, aurora])).toBe("personal");
  });

  it("a gestora escolhida dá a chave pelo id dela", () => {
    expect(accountKey(3, [personal, aurora])).toBe(3);
  });

  it("concorda com o cabeçalho: gestora fora da lista cai na pessoal nos dois", () => {
    expect(effectiveFundId(3, [personal])).toBeNull();
    expect(accountKey(3, [personal])).toBe("personal");
    expect(accountHeaders(3, [personal])).toEqual({});
  });

  it("antes da lista a escolha lembrada dá a chave e o cabeçalho", () => {
    expect(accountKey(3, undefined)).toBe(3);
    expect(accountHeaders(3, undefined)).toEqual({ "X-Account": "3" });
  });

  it("evento sem conta é da carteira pessoal; com conta, da gestora", () => {
    expect(eventAccountKey(null)).toBe("personal");
    expect(eventAccountKey(3)).toBe(3);
  });
});

describe("Fundo Soberano", () => {
  it("só o papel de presidente marca a conta do fundo", () => {
    expect(isSovereignAccount(sovereign)).toBe(true);
    expect(isSovereignAccount(aurora)).toBe(false);
    expect(isSovereignAccount(personal)).toBe(false);
    expect(isSovereignAccount(null)).toBe(false);
  });

  it("cada conta tem a cor da sua expansão: a pessoal nenhuma, a gestora a verde e o Fundo Soberano a do governo", () => {
    expect(accountTone(personal)).toBe("personal");
    expect(accountTone(null)).toBe("personal");
    expect(accountTone(aurora)).toBe("fund");
    expect(accountTone(sovereign)).toBe("government");
  });

  it("só a gestora de verdade conta como gestora: nem a pessoal nem o Fundo Soberano", () => {
    expect(isManagedFundAccount(aurora)).toBe(true);
    expect(isManagedFundAccount(sovereign)).toBe(false);
    expect(isManagedFundAccount(personal)).toBe(false);
  });

  it("o id 0 do fundo vai em X-Account como qualquer outra conta", () => {
    expect(accountHeaders(0, [personal, sovereign])).toEqual({ "X-Account": "0" });
    expect(accountKey(0, [personal, sovereign])).toBe(0);
  });

  it("há escolha de conta com Gestoras ou com Governo ligado", () => {
    expect(hasAccountChoice({ funds_enabled: true, government_enabled: false })).toBe(true);
    expect(hasAccountChoice({ funds_enabled: false, government_enabled: true })).toBe(true);
    expect(hasAccountChoice({ funds_enabled: false, government_enabled: false })).toBe(false);
    expect(hasAccountChoice(undefined)).toBe(false);
  });
});
