import { config } from "./config";

export function queueOptions() {
  return { connection: { url: config.redisUrl }, concurrency: config.concurrency };
}
