import { useState, type PropsWithChildren } from "react";
import { useSimulationState } from "@/shared/hooks/queries/useSimulationState";
import { ResumeSpeedContext } from "./ResumeSpeedContext";
import { resumeSpeedAfter } from "./resume-speed";

/** A última velocidade em que a partida correu, venha de quem vier: é nela que o play retoma. */
export function ResumeSpeedProvider({ children }: PropsWithChildren) {
  const { data } = useSimulationState();
  const speed = data?.speed ?? 0;
  const [resumeSpeed, setResumeSpeed] = useState(1);
  const next = resumeSpeedAfter(resumeSpeed, speed);
  if (next !== resumeSpeed) setResumeSpeed(next);

  return <ResumeSpeedContext.Provider value={resumeSpeed}>{children}</ResumeSpeedContext.Provider>;
}
