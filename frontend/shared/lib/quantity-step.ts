type StepModifiers = { shift: boolean; ctrl: boolean };

/** Quantos passos um toque anda conforme as teclas seguradas: Shift 5, Ctrl 10, os dois 100. */
export function stepMultiplier({ shift, ctrl }: StepModifiers) {
  if (shift && ctrl) return 100;
  if (ctrl) return 10;
  return shift ? 5 : 1;
}

/** A quantidade depois de andar `steps` passos (negativo diminui), dentro dos limites; sem eles, um passo é o mínimo. */
export function steppedQuantity(
  value: number,
  step: number,
  steps: number,
  { min = step, max = Number.POSITIVE_INFINITY }: { min?: number; max?: number } = {},
) {
  return Math.min(max, Math.max(min, value + step * steps));
}
