import { useContext } from "react";
import { ResumeSpeedContext } from "../context/resume-speed";

/** A velocidade em que o play retoma a partida pausada. */
export function useResumeSpeed() {
  const speed = useContext(ResumeSpeedContext);
  if (speed === null) throw new Error("useResumeSpeed must be used within ResumeSpeedProvider");
  return speed;
}
