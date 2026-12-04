import { useSyncExternalStore } from "react";

// A altura anda em degraus: um redimensionamento pequeno não recria o gráfico
const STEP = 20;
const FALLBACK = 800;

const subscribe = (notify: () => void) => {
  window.addEventListener("resize", notify);
  return () => window.removeEventListener("resize", notify);
};

const read = () => Math.round(window.innerHeight / STEP) * STEP;

/** A altura da janela, em degraus de 20 px. */
export const useViewportHeight = () => useSyncExternalStore(subscribe, read, () => FALLBACK);
