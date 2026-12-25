/** Linha do tempo da animação: o que o reprodutor precisa de um tópico. */
export interface Timeline {
  beats: readonly { start: number; step: number }[];
  /** Duração total, em segundos. */
  duration: number;
}

export interface PlayerState {
  /** Tempo corrido da animação, em segundos. */
  elapsed: number;
  playing: boolean;
  /** Conta as voltas: a cena recomeça do zero quando muda. */
  run: number;
  /** Conta os saltos: a cena volta ao começo do trecho mesmo quando ele já estava tocando. */
  seek: number;
}

export type PlayerAction = { type: "tick"; seconds: number } | { type: "toggle" } | { type: "jump"; start: number };

/** Sem movimento reduzido a animação toca do começo; com ele, o tópico abre parado no último trecho. */
export function initialPlayerState(timeline: Timeline, reduced: boolean): PlayerState {
  return { elapsed: reduced ? timeline.duration : 0, playing: !reduced, run: 0, seek: 0 };
}

export const isEnded = (state: PlayerState, timeline: Timeline) => state.elapsed >= timeline.duration;

/** O relógio só corre com a animação tocando, sem nada segurando o palco e antes do fim. */
export const isRunning = (state: PlayerState, timeline: Timeline, held: boolean) =>
  state.playing && !held && !isEnded(state, timeline);

/** Índice do último trecho que já começou. */
export function beatAt(timeline: Timeline, elapsed: number) {
  let current = 0;
  timeline.beats.forEach((beat, index) => {
    if (beat.start <= elapsed) current = index;
  });
  return current;
}

/** Início do primeiro trecho do passo. */
export const stepStart = (timeline: Timeline, step: number) =>
  timeline.beats.find((beat) => beat.step === step)?.start ?? 0;

/** Quanto do passo já passou, de 0 a 1: o passo termina onde o próximo começa (ou na duração). */
export function stepProgress(timeline: Timeline, step: number, elapsed: number) {
  const start = stepStart(timeline, step);
  const end = timeline.beats.find((beat) => beat.step > step)?.start ?? timeline.duration;
  if (end <= start) return 0;
  return Math.min(Math.max((elapsed - start) / (end - start), 0), 1);
}

/** Tempo no formato do relógio do reprodutor: 5 s vira "0:05". */
export function formatClock(seconds: number) {
  const whole = Math.floor(Math.max(seconds, 0));
  return `${Math.floor(whole / 60)}:${String(whole % 60).padStart(2, "0")}`;
}

/** A animação para no último trecho; "Rever" recomeça do primeiro. */
export function playerReducer(timeline: Timeline) {
  return (state: PlayerState, action: PlayerAction): PlayerState => {
    switch (action.type) {
      case "tick": {
        const elapsed = Math.min(state.elapsed + action.seconds, timeline.duration);
        return { ...state, elapsed, playing: elapsed < timeline.duration && state.playing };
      }
      case "toggle":
        return isEnded(state, timeline)
          ? { ...state, elapsed: 0, playing: true, run: state.run + 1 }
          : { ...state, playing: !state.playing };
      case "jump":
        // Quem salta depois do fim volta a tocar; quem pausou continua pausado
        return {
          ...state,
          elapsed: action.start,
          playing: isEnded(state, timeline) || state.playing,
          seek: state.seek + 1,
        };
    }
  };
}
