const BASE = "http://127.0.0.1:8000/api";
async function request(path, options = {}) {
  const response = await fetch(`${BASE}${path}`, options);
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(typeof data.detail === "string" ? data.detail : JSON.stringify(data.detail || data));
  return data;
}
export const api = {
  health: () => request("/health"),
  dashboard: () => request("/dashboard"),
  openapi: () => request("/openapi"),
  upload: (file) => { const body = new FormData(); body.append("file", file); return request("/openapi/upload", { method: "POST", body }); },
  testcases: () => request("/testcases"),
  generate: () => request("/testcases/generate", { method: "POST" }),
  execute: () => request("/execution/run", { method: "POST" }),
  results: () => request("/results"),
  buildReport: () => request("/reports/build", { method: "POST" }),
  compareMaven: () => request("/reports/compare-maven", { method: "POST" }),
  reports: () => request("/reports"),
};