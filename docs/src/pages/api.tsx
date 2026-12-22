import type { ReactNode } from "react";
import Layout from "@theme/Layout";
import ScalarReference from "@site/src/components/ScalarReference";

export default function Api(): ReactNode {
  return (
    <Layout title="API" description="As rotas HTTP do jogo" noFooter>
      <ScalarReference />
    </Layout>
  );
}
