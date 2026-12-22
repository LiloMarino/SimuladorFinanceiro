import { useEffect, useRef, type ReactNode } from "react";
import { useColorMode } from "@docusaurus/theme-common";
import { referenceConfig } from "./config";
import styles from "./styles.module.css";

type Reference = ReturnType<typeof import("@scalar/api-reference").createApiReference>;

export default function ScalarReference(): ReactNode {
  const { colorMode } = useColorMode();
  const host = useRef<HTMLDivElement>(null);
  const reference = useRef<Reference>(null);
  const dark = colorMode === "dark";
  const darkRef = useRef(dark);
  darkRef.current = dark;

  // O Scalar e o OpenAPI descem só nesta página
  useEffect(() => {
    let cancelled = false;
    Promise.all([
      import("../../../node_modules/@scalar/api-reference/dist/browser/standalone.esm.js"),
      import("@site/openapi.json"),
    ]).then(([{ createApiReference }, spec]) => {
      if (cancelled || !host.current) return;
      reference.current = createApiReference(host.current, referenceConfig(spec.default, darkRef.current));
    });
    return () => {
      cancelled = true;
      reference.current?.destroy();
      reference.current = null;
      document.body.classList.remove("light-mode", "dark-mode");
    };
  }, []);

  useEffect(() => {
    const current = reference.current;
    current?.updateConfiguration({ ...current.getConfiguration(), forceDarkModeState: dark ? "dark" : "light" });
    document.body.classList.toggle("dark-mode", dark);
    document.body.classList.toggle("light-mode", !dark);
  }, [dark]);

  return (
    <div className={styles.reference}>
      <div ref={host} />
    </div>
  );
}
