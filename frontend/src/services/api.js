import axios from 'axios';

export const TOKEN_KEY = 'jobtrack_token';
export const UNAUTHORIZED_EVENT = 'jobtrack:unauthorized';

// The only place the backend URL is read. Configure it in .env (VITE_API_BASE_URL).
const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000',
  timeout: 15000,
});

export const tokenStore = {
  get: () => {
    try { return localStorage.getItem(TOKEN_KEY); } catch { return null; }
  },
  set: (t) => {
    try { localStorage.setItem(TOKEN_KEY, t); } catch { /* storage unavailable */ }
  },
  clear: () => {
    try { localStorage.removeItem(TOKEN_KEY); } catch { /* storage unavailable */ }
  },
};

api.interceptors.request.use((config) => {
  const token = tokenStore.get();
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

api.interceptors.response.use(
  (res) => res,
  (error) => {
    const url = error.config?.url || '';
    const isAuthCall = url.includes('/api/auth/');
    if (error.response?.status === 401 && !isAuthCall) {
      tokenStore.clear();
      window.dispatchEvent(new Event(UNAUTHORIZED_EVENT));
    }
    return Promise.reject(error);
  }
);

// Turns any axios/FastAPI error into a readable string.
export function getErrorMessage(error) {
  if (!error) return 'Something went wrong.';
  if (error.response) {
    const detail = error.response.data?.detail;
    if (typeof detail === 'string') return detail;
    if (Array.isArray(detail)) return detail.map((d) => d.msg).filter(Boolean).join(' ');
    return `Request failed (${error.response.status}).`;
  }
  if (error.request) return 'Cannot reach the server. Check your connection and API URL.';
  return error.message || 'Something went wrong.';
}

export default api;
