import { createFormControl } from "react-hook-form";
import { describe, expect, it } from "vitest";
import type { CreateSimulationRequest, SimulationSettingsData } from "@/types";
import { RulesSync } from "./rules-sync";
import { settings } from "./settings.fixture";
import { toFormValues, type SimulationFormValues } from "./simulation-form";

/** Um navegador com o formulário das regras aberto. */
function openEditor() {
  const { formControl: form } = createFormControl<SimulationFormValues>({ defaultValues: toFormValues(settings) });
  // O useForm marca o formulário como montado; sem isso o getValues devolve os valores iniciais
  form.control._state.mount = true;
  return { form, sync: new RulesSync(form, settings) };
}

/** A sala: cada gravação chega a todos os navegadores, inclusive ao de quem gravou. */
function openRoom(editors: ReturnType<typeof openEditor>[]) {
  const saved: string[] = [];
  const send = async (body: CreateSimulationRequest) => {
    saved.push(body.name);
    for (const { sync } of editors) void sync.receive(body as SimulationSettingsData);
    return Promise.resolve(true);
  };
  return { saved, send };
}

describe("regras da sala com duas pessoas editando", () => {
  it("a mudança de uma chega à outra e para ali, sem voltar", async () => {
    const [host, promoted] = [openEditor(), openEditor()];
    const { saved, send } = openRoom([host, promoted]);

    promoted.form.setValue("name", "Sala da Ana");
    // Cada mudança do formulário, inclusive a que chega do servidor, agenda um salvamento nos dois
    for (let round = 0; round < 5; round++) {
      await Promise.all([promoted.sync.save(send), host.sync.save(send)]);
    }

    expect(saved).toEqual(["Sala da Ana"]);
    expect(host.form.getValues("name")).toBe("Sala da Ana");
  });

  it("a mudança feita durante um salvamento é gravada em seguida, e o eco não a apaga", async () => {
    const editor = openEditor();
    const { saved, send } = openRoom([editor]);

    editor.form.setValue("name", "Sala");
    await editor.sync.save(async (body) => {
      editor.form.setValue("name", "Sala da Ana");
      return send(body);
    });
    await editor.sync.save(send);

    expect(saved).toEqual(["Sala", "Sala da Ana"]);
    expect(editor.form.getValues("name")).toBe("Sala da Ana");
  });

  it("a gravação recusada mantém as últimas regras confirmadas", async () => {
    const editor = openEditor();
    editor.form.setValue("name", "Recusada");
    await editor.sync.save(() => Promise.resolve(false));
    expect(editor.sync.confirmed.name).toBe(settings.name);
  });
});
