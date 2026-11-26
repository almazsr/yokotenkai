export const config = {
  redisUrl: process.env.REDIS_URL ?? "redis://localhost:6379/0",
  concurrency: Number(process.env.WORKER_CONCURRENCY ?? 4),
};
