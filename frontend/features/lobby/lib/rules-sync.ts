import { Mutex } from "async-mutex";
import type { UseFormReturn } from "react-hook-form";
import type { CreateSimulationRequest, SimulationSettingsData } from "@/types";
import { isSameRules, toFormValues, toSettingsBody, type SimulationFormValues } from "./simulation-form";

type RulesForm = Pick<UseFormReturn<SimulationFormValues>, "getValues" | "reset">;

/**
 * As regras da sala entre o formulário e o servidor, com mais de uma pessoa editando.
 * Uma operação por vez, na ordem em que chegaram.
 */
export class RulesSync {
  private readonly form: RulesForm;
  private readonly queue = new Mutex();
  /** O último corpo que saiu daqui ou chegou do servidor: só o que difere dele é enviado */
  private known: CreateSimulationRequest;
  /** As últimas regras que o servidor gravou */
  confirmed: SimulationFormValues;

  constructor(form: RulesForm, initial: SimulationSettingsData) {
    this.form = form;
    this.confirmed = toFormValues(initial);
    this.known = toSettingsBody(this.confirmed);
  }

  /** O aviso igual ao último envio é o eco do próprio salvamento, e o formulário pode já estar à frente dele. */
  receive(settings: SimulationSettingsData): Promise<void> {
    return this.queue.runExclusive(() => {
      if (!isSameRules(settings, this.known)) this.apply(settings);
    });
  }

  /** Regras que o servidor já gravou (as de fábrica, um preset) entram no formulário. */
  load(request: () => Promise<SimulationSettingsData>): Promise<void> {
    return this.queue.runExclusive(async () => this.apply(await request()));
  }

  /**
   * O corpo sai do formulário na vez deste salvamento: o que chegou de outra pessoa enquanto
   * ele esperava já está ali, e igual ao conhecido não há o que enviar. `send` diz se o servidor gravou.
   */
  save(send: (body: CreateSimulationRequest, values: SimulationFormValues) => Promise<boolean>): Promise<void> {
    return this.queue.runExclusive(async () => {
      const values = this.form.getValues();
      const body = toSettingsBody(values);
      if (JSON.stringify(body) === JSON.stringify(this.known)) return;
      this.known = body;
      if (await send(body, values)) this.confirmed = values;
    });
  }

  private apply(settings: SimulationSettingsData) {
    this.confirmed = toFormValues(settings);
    this.known = toSettingsBody(this.confirmed);
    this.form.reset(this.confirmed);
  }
}
