export const money = (cents: number) => `$${(cents / 100).toFixed(2)}`;
export const plural = (n: number, w: string) => `${n} ${w}${n === 1 ? "" : "s"}`;
