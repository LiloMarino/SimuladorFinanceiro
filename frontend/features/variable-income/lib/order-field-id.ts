/** Os ids dos campos da boleta; a boleta compacta (no diálogo do gráfico) tem ids próprios para conviver com a da página. */
export const orderFieldId = (
  field: "form" | "size" | "limit" | "margin" | "trigger" | "triggerSwitch" | "exitSwitch" | "target" | "protection",
  compact = false,
) => `order-${compact ? "compact-" : ""}${field}`;
