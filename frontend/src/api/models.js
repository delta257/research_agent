export async function fetchModels() {
  const resp = await fetch("/api/models");
  if (!resp.ok) {
    throw new Error(`HTTP ${resp.status}`);
  }
  return resp.json();
}
