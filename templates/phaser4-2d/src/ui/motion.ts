export function duration(name: "dialog-enter" | "spark") {
  const time = getComputedStyle(document.documentElement).getPropertyValue(`--ui-${name}`).trim();
  const multiplier = time.endsWith("ms") ? 1 : 1000;
  return Math.round(Number.parseFloat(time) * multiplier);
}
