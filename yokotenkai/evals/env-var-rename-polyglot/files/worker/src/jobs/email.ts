export async function sendEmail(to: string, body: string) {
  return { to, body, queued: true };
}
