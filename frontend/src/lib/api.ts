import axios from "axios";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export const api = axios.create({
  baseURL: API_BASE,
  withCredentials: true
});

export function setAuthToken(token: string | null) {
  if (token) api.defaults.headers.common.Authorization = `Bearer ${token}`;
  else delete api.defaults.headers.common.Authorization;
}

export function setCompanyHeader(companyId: string | null) {
  if (companyId) api.defaults.headers.common["X-Company-Id"] = companyId;
  else delete api.defaults.headers.common["X-Company-Id"];
}
