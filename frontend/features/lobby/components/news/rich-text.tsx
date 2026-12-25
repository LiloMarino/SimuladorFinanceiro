import { splitInlineMarks } from "../../lib/news";

/** Texto do changelog, com os trechos de código e de negrito destacados. */
export function RichText({ text }: { text: string }) {
  return splitInlineMarks(text).map((part, index) => {
    if (part.kind === "code") {
      return (
        <code key={index} className="rounded-sm bg-muted px-1 font-mono text-[13px]">
          {part.text}
        </code>
      );
    }
    if (part.kind === "bold") {
      return (
        <b key={index}>
          <RichText text={part.text} />
        </b>
      );
    }
    return part.text;
  });
}
