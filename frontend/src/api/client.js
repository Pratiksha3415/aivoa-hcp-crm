const BASE = "/api";

async function handle(res) {
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || `Request failed: ${res.status}`);
  }
  return res.json();
}

export const api = {
  listHCPs: () => fetch(`${BASE}/hcps`).then(handle),

  listInteractions: (hcpId) =>
    fetch(`${BASE}/interactions${hcpId ? `?hcp_id=${hcpId}` : ""}`).then(handle),

  createInteraction: (payload) =>
    fetch(`${BASE}/interactions`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }).then(handle),

  sendChatMessage: (payload) =>
    fetch(`${BASE}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }).then(handle),
};
