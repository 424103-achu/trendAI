import axios from "axios";

const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL + "/api",
  headers: { "Content-Type": "application/json" },
});

// Attach JWT on every request
api.interceptors.request.use((config) => {
  if (typeof window !== "undefined") {
    const token = localStorage.getItem("access_token");
    if (token) config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Auto-logout on 401
api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401 && typeof window !== "undefined") {
      localStorage.removeItem("access_token");
      window.location.href = "/login";
    }
    return Promise.reject(err);
  }
);

// ── Auth ──────────────────────────────────────────────────────────────
export const authApi = {
  register: (email, password) =>
    api.post("/auth/register", { email, password }),
  login: async (email, password) => {
    const res = await api.post("/auth/login", { email, password });
    localStorage.setItem("access_token", res.data.access_token);
    return res.data;
  },
  me: () => api.get("/auth/me"),
  logout: () => {
    localStorage.removeItem("access_token");
    window.location.href = "/login";
  },
};

// ── Pipeline ──────────────────────────────────────────────────────────
export const pipelineApi = {
  run: () => api.post("/pipeline/run"),
};

// ── Data ──────────────────────────────────────────────────────────────
export const trendsApi = {
  list: (params) => api.get("/trends", { params }),
  get: (id) => api.get(`/trends/${id}`),
};

export const ideasApi = {
  list: (params) => api.get("/ideas", { params }),
};

export const hooksApi = {
  list: (params) => api.get("/hooks", { params }),
};

export const plannerApi = {
  get: () => api.get("/planner"),
};

export const analyticsApi = {
  list: () => api.get("/analytics"),
  submit: (data) => api.post("/analytics", data),
};

export default api;
