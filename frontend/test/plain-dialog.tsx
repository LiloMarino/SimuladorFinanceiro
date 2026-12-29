import type { ComponentProps } from "react";

// O diálogo sem portal nem foco: a marcação inteira sai no render do servidor, com as classes e variantes pedidas

export const Dialog = ({ children }: ComponentProps<"div">) => <>{children}</>;

export const DialogContent = (props: ComponentProps<"section">) => <section {...props} />;

export const DialogHeader = ({ variant, ...props }: ComponentProps<"header"> & { variant?: string }) => (
  <header data-variant={variant} {...props} />
);

export const DialogTitle = ({ children, ...props }: ComponentProps<"h2">) => <h2 {...props}>{children}</h2>;

export const DialogDescription = (props: ComponentProps<"p">) => <p {...props} />;

export const DialogBody = (props: ComponentProps<"div">) => <div {...props} />;

export const DialogFooter = ({ variant, ...props }: ComponentProps<"footer"> & { variant?: string }) => (
  <footer data-variant={variant} {...props} />
);
