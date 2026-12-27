import {
  AssemblyVoteForm as VentureVoteForm,
  type ChoiceText,
} from "@/features/ventures/components/assembly-vote-form";
import { useCastAssemblyVote } from "../hooks/mutations/useCastAssemblyVote";
import type { AssemblyCurrent } from "../lib/fund-assembly";
import { FUND_WORDS } from "../lib/fund-words";
import { mergeChoices } from "../lib/fund-merge";

/** O que cada lado do voto significa na pauta; a fusão diz o nome das gestoras. */
function choicesOf(assembly: AssemblyCurrent): ChoiceText {
  if (assembly.agenda === "MERGE" && assembly.merge !== null) {
    const hints = mergeChoices(assembly.merge);
    return { favor: { title: "A favor", hint: hints.favor }, against: { title: "Contra", hint: hints.against } };
  }
  if (assembly.agenda === "FEE_INCREASE") {
    return {
      favor: { title: "A favor", hint: "A taxa sobe" },
      against: { title: "Contra", hint: "A taxa fica como está" },
    };
  }
  if (assembly.agenda === "RISK_TYPE_CHANGE") {
    return {
      favor: { title: "A favor", hint: "O tipo muda" },
      against: { title: "Contra", hint: "O tipo fica como está" },
    };
  }
  return {
    favor: { title: "A favor", hint: "A gestão passa ao candidato" },
    against: { title: "Contra", hint: "O gestor atual fica" },
  };
}

type AssemblyVoteFormProps = { fundId: number; assembly: AssemblyCurrent; myQuotas: string };

/** O voto numa pauta da gestora. */
export function AssemblyVoteForm({ fundId, assembly, myQuotas }: AssemblyVoteFormProps) {
  const vote = useCastAssemblyVote(fundId);

  return (
    <VentureVoteForm
      words={FUND_WORDS}
      assemblyId={assembly.id}
      options={choicesOf(assembly)}
      myVote={assembly.my_vote}
      myQuotas={myQuotas}
      pending={vote.isPending}
      onConfirm={(inFavor, done) => vote.mutate({ agenda: assembly.agenda, in_favor: inFavor }, { onSuccess: done })}
    />
  );
}
