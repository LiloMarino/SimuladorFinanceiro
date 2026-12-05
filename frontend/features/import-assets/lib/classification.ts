export type Classification = { sector: string; segment: string };

/** Trocar de setor zera o segmento: ele pertence à lista do setor anterior. Escolher o mesmo setor não muda nada. */
export function changeSector(current: Classification, sector: string): Classification {
  return sector === current.sector ? current : { sector, segment: "" };
}

/** As opções do campo: o valor escolhido que ainda não está na lista (recém-criado) entra no fim para o botão mostrá-lo. */
export function optionsWithChosen(known: readonly string[], chosen: string): { value: string; label: string }[] {
  const names = chosen && !known.includes(chosen) ? [...known, chosen] : known;
  return names.map((name) => ({ value: name, label: name }));
}
