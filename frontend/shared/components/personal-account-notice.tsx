import { Wallet } from "lucide-react";
import { Alert, AlertDescription } from "@/shared/components/ui/alert";
import { Button } from "@/shared/components/ui/button";
import { useActiveAccount } from "@/shared/hooks/useActiveAccount";

/** Aviso de quem opera pela carteira de uma gestora: uma frase de quem o usa, com o botão para a carteira pessoal embaixo. */
export function PersonalAccountNotice({ children }: { children: string }) {
  const { switchAccount } = useActiveAccount();

  return (
    <Alert variant="warning">
      <Wallet />
      <AlertDescription>{children}</AlertDescription>
      <Button className="col-span-full mt-2 w-full" size="sm" variant="outline" onClick={() => switchAccount(null)}>
        Usar minha carteira
      </Button>
    </Alert>
  );
}
