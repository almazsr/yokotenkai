import { money } from "../lib/format";

export const Price = ({ cents }: { cents: number }) => money(cents);
