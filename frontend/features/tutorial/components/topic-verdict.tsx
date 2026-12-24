import { ThumbsDown, ThumbsUp } from "lucide-react";
import { Alert, AlertDescription } from "@/shared/components/ui/alert";
import type { Topic } from "../lib/topics";
import { RichText } from "./rich-text";

type ConceptVerdict = NonNullable<Extract<Topic, { kind: "concept" }>["verdict"]>;

/** O bom e o ruim do conceito: dois avisos, um para cada lado. */
export function TopicVerdict({ verdict }: { verdict: ConceptVerdict }) {
  return (
    <div className="mt-auto grid gap-2 short:gap-1.5">
      {/* Bom */}
      <Alert variant="success" tone="strong">
        <ThumbsUp />
        <AlertDescription>
          <strong className="text-success">Bom:</strong> <RichText text={verdict.good} />
        </AlertDescription>
      </Alert>

      {/* Ruim */}
      <Alert variant="destructive" tone="strong">
        <ThumbsDown />
        <AlertDescription>
          <strong className="text-destructive">Ruim:</strong> <RichText text={verdict.bad} />
        </AlertDescription>
      </Alert>
    </div>
  );
}
