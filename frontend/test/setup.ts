import { vi } from "vitest";

// Cada arquivo de teste carrega os módulos do zero: um componente em cache
// continua ligado aos mocks do arquivo que o carregou primeiro.
vi.resetModules();
