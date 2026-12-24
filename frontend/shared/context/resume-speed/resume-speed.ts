/** A velocidade em que o play retoma: a última em que a partida correu. A pausa a preserva. */
export function resumeSpeedAfter(previous: number, speed: number) {
  return speed > 0 ? speed : previous;
}
