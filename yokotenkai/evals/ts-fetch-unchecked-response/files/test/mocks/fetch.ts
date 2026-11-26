// Test helper: fake fetch that always succeeds
export const okFetch = async (body: unknown) => ({ ok: true, status: 200, json: async () => body });
