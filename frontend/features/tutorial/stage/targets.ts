/** Procura um elemento do palco; o cursor e o destaque apontam para o que ele devolve. */
export type Finder = (root: HTMLElement) => HTMLElement | null;

const normalize = (text: string | null) => (text ?? "").replace(/ /g, " ").replace(/\s+/g, " ").trim();

const all = (root: HTMLElement, selector: string) => Array.from(root.querySelectorAll<HTMLElement>(selector));

/** Linha da tabela que contém o texto (o ticker, por exemplo). */
export const tableRow =
  (text: string): Finder =>
  (root) =>
    all(root, "tr").find((row) => normalize(row.textContent).includes(text)) ?? null;

/** Linha do livro de ofertas que contém o texto (um preço ou o nome de quem pôs a oferta). */
export const bookRow =
  (text: string): Finder =>
  (root) =>
    all(root, "[data-book-row]").find((row) => normalize(row.textContent).includes(text)) ?? null;

/** Última linha do livro de ofertas que contém o texto: a do corpo do livro, depois da faixa "Suas ordens". */
export const lastBookRow =
  (text: string): Finder =>
  (root) =>
    all(root, "[data-book-row]")
      .filter((row) => normalize(row.textContent).includes(text))
      .at(-1) ?? null;

export const tableHeader =
  (text: string): Finder =>
  (root) =>
    all(root, "th").find((cell) => normalize(cell.textContent).includes(text)) ?? null;

/** O controle que se vê: a chave e a caixa de seleção do Base UI põem o id num campo escondido, logo depois dele. */
function visibleControl(element: HTMLElement | null) {
  if (element?.getAttribute("aria-hidden") !== "true") return element;
  let sibling = element.previousElementSibling;
  while (sibling && !sibling.matches('[role="switch"], [role="checkbox"]')) sibling = sibling.previousElementSibling;
  return (sibling as HTMLElement | null) ?? element;
}

export const byId =
  (id: string): Finder =>
  (root) =>
    visibleControl(root.querySelector<HTMLElement>(`#${id}`));

/** Botão cujo texto é exatamente este (o seletor "Limitada", o "Comprar" do par Comprar/Vender). */
export const buttonNamed =
  (text: string): Finder =>
  (root) =>
    all(root, "button").find((button) => normalize(button.textContent) === text) ?? null;

/** O último botão que começa com o texto: o de enviar a ordem vem depois dos seletores. */
export const lastButtonStartingWith =
  (text: string): Finder =>
  (root) =>
    all(root, "button")
      .filter((button) => normalize(button.textContent).startsWith(text))
      .at(-1) ?? null;

export const bySelector =
  (selector: string): Finder =>
  (root) =>
    root.querySelector<HTMLElement>(selector);

/** Bloco de linhas de resumo (`dl`) que tem um rótulo começando com o texto: o resumo da boleta com o total e o caixa. */
export const summaryWithLabel =
  (text: string): Finder =>
  (root) =>
    all(root, "dt")
      .find((label) => normalize(label.textContent).startsWith(text))
      ?.closest<HTMLElement>("dl") ?? null;

/** Cartão (`Card`) que contém o texto: o quadro "Margem" do resumo da boleta. */
export const cardWithText =
  (text: string): Finder =>
  (root) =>
    all(root, '[data-slot="card"]').find((card) => normalize(card.textContent).includes(text)) ?? null;

/** O rótulo de marca cujo texto é exatamente este: o "12" embaixo do controle do prazo. */
export const markLabel =
  (text: string): Finder =>
  (root) =>
    all(root, "span").find((span) => normalize(span.textContent) === text) ?? null;

/** O elemento mais interno que começa com o texto: um selo como "Nota A · SELIC + 5". */
export const innermostStartingWith =
  (text: string): Finder =>
  (root) =>
    all(root, "*")
      .filter((element) => normalize(element.textContent).startsWith(text))
      .at(-1) ?? null;
