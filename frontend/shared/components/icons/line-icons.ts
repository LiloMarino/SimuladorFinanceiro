import { createLucideIcon } from "lucide-react";

// Ícones que o lucide-react não traz, como dado no padrão dele (24×24, traço 2, currentColor):
// cada um é um LucideIcon. Os avisos de licença dos que vêm de fora estão em third-party-licenses.txt

export const ChameleonIcon = createLucideIcon("chameleon", [
  ["path", { d: "M2 21h20", key: "1" }],
  [
    "path",
    {
      d: "M11 16c4 0 6-1.5 7-4 2.5 0 4-.8 4-2.5C22 6.5 18.5 4 15 4l-1.5 3.5C10.5 7 8 8.5 7.5 11.5 4.5 11 2 12.8 2 15.2a2.9 2.9 0 0 0 5.8 0 1.4 1.4 0 0 0-2.8 0",
      key: "2",
    },
  ],
  ["path", { d: "M12 16v5", key: "3" }],
  ["path", { d: "M17 14v7", key: "4" }],
  ["path", { d: "M17.5 8h.01", key: "5" }],
]);

export const SnowballIcon = createLucideIcon("snowball", [
  ["path", { d: "M2 10l20 11", key: "1" }],
  ["circle", { cx: "15.6", cy: "11.2", r: "5.5", key: "2" }],
  ["path", { d: "M15.6 9a2.2 2.2 0 0 1 2.2 2.2", key: "3" }],
  ["path", { d: "M4 5l3.5 1.9", key: "4" }],
  ["path", { d: "M8 2.5l2 1.1", key: "5" }],
]);

export const RoadRollerIcon = createLucideIcon("road-roller", [
  ["path", { d: "M11.5 13.5a5.5 5.5 0 0 1 10 0z", fill: "currentColor", strokeWidth: "1", key: "1" }],
  ["path", { d: "M11.5 18.5a5.5 5.5 0 0 0 10 0z", fill: "currentColor", strokeWidth: "1", key: "2" }],
  ["path", { d: "M8.5 16H22.5", key: "3" }],
  ["circle", { cx: "4.5", cy: "18.5", r: "2.5", key: "4" }],
  ["path", { d: "M2 13.5V11h6.5v5", key: "5" }],
  ["path", { d: "M3 11V4h5.5v7", key: "6" }],
  ["path", { d: "M1.5 4H10", key: "7" }],
]);

export const TightropeIcon = createLucideIcon("tightrope", [
  ["circle", { cx: "12", cy: "3.5", r: "1.8", key: "1" }],
  ["path", { d: "M12 7.5v4.5", key: "2" }],
  ["path", { d: "M5 10.5l14-3", key: "3" }],
  ["path", { d: "M12 12l-2 5.3M12 12l2.5 2-.3 3.3", key: "4" }],
  ["path", { d: "M3 16q9 3 18 0", key: "5" }],
  ["path", { d: "M3 14v8M21 14v8", key: "6" }],
]);

// Adaptado de with icons (Evergrow, MIT): https://github.com/withevergrow/withicons
export const CheckeredFlagIcon = createLucideIcon("checkered-flag", [
  [
    "path",
    {
      d: "M5 3.5Q6.875 2.56 8.75 2.56L8.75 6.23Q6.875 6.23 5 7.17ZM12.5 3.5Q14.375 4.44 16.25 4.44L16.25 8.1Q14.375 8.1 12.5 7.17ZM8.75 6.23Q10.625 6.23 12.5 7.17L12.5 10.8Q10.625 9.9 8.75 9.9ZM16.25 8.1Q18.125 8.1 20 7.17L20 10.8Q18.125 11.8 16.25 11.8ZM5 10.8Q6.875 9.9 8.75 9.9L8.75 13.6Q6.875 13.6 5 14.5ZM12.5 10.8Q14.375 11.8 16.25 11.8L16.25 15.4Q14.375 15.4 12.5 14.5Z",
      fill: "currentColor",
      stroke: "none",
      key: "1",
    },
  ],
  ["path", { d: "M5 3.5Q8.75 1.62 12.5 3.5Q16.25 5.37 20 3.5V14.5Q16.25 16.4 12.5 14.5Q8.75 12.6 5 14.5", key: "2" }],
  ["path", { d: "M5 22V3.5", key: "3" }],
]);

// Do Lucide Lab (Lucide Contributors, ISC): https://github.com/lucide-icons/lucide-lab
export const WhaleIcon = createLucideIcon("whale", [
  ["path", { d: "M18 9.1V5a2 2 0 0 0-4 0m4 0a2 2 0 0 1 4 0", key: "1" }],
  [
    "path",
    {
      d: "M6 9.7L3.9 8.4C2.7 7.7 2 6.4 2 5V3c2 0 4 2 4 2s2-2 4-2v2c0 1.4-.7 2.7-1.9 3.4l-3.8 2.4A5 5 0 0 0 7 20h12c1.7 0 3-1.3 3-3v-3c0-2.8-2.2-5-5-5c-2.7 0-5.1 1.4-6.4 3.6L9.7 14A2 2 0 0 1 6 13Zm9 5.3h.01",
      key: "2",
    },
  ],
]);

// Do Lucide Lab (Lucide Contributors, ISC): https://github.com/lucide-icons/lucide-lab
export const UnicornIcon = createLucideIcon("unicorn", [
  ["path", { d: "m15.6 4.8l2.7 2.3M15.5 10S19 7 22 2c-6 2-10 5-10 5m-.5 5H11", key: "1" }],
  ["path", { d: "M5 15a4 4 0 0 0 4 4h7.8l.3.3a3 3 0 0 0 4-4.46L12 7c0-3-1-5-1-5S8 3 8 7c-4 1-6 3-6 3", key: "2" }],
  ["path", { d: "M2 4.5C4 3 6 3 6 3l2 4M6.14 17.8S4 19 2 22", key: "3" }],
]);

// Do coolicons (Kryston Schwarze, MIT): https://github.com/krystonschwarze/coolicons
export const WolfIcon = createLucideIcon("wolf", [
  [
    "path",
    {
      d: "m21 11l-2 2l2 2l-5 2l-1 2c-.613 1.226-1.774 2-3 2s-2.387-.774-3-2l-1-2l-5-2l2-2l-2-2l1-1c.64-.64 1-1.72 1-3V5c0-.738.631-1.369 1-1l2 2c.64.64 1.72 1 3 1h2c1.28 0 2.36-.36 3-1l2-2c.369-.369 1 .262 1 1v2c0 1.28.36 2.36 1 3zM9 11l1 1m5-1l-1 1m-2 6h.01",
      key: "1",
    },
  ],
]);
