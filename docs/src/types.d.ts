// O pacote pronto do Scalar leva o próprio CSS e não publica tipos ao lado
declare module "*/standalone.esm.js" {
  export const createApiReference: typeof import("@scalar/api-reference").createApiReference;
}
