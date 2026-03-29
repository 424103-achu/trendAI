import { create } from "zustand";
import { authApi } from "@/lib/api";

export const useAuthStore = create((set) => ({
  user: null,
  loading: false,
  error: null,

  login: async (email, password) => {
    set({ loading: true, error: null });
    try {
      await authApi.login(email, password);
      const res = await authApi.me();
      set({ user: res.data, loading: false });
    } catch (err) {
      set({ error: err.response?.data?.detail || "Login failed", loading: false });
    }
  },

  register: async (email, password) => {
    set({ loading: true, error: null });
    try {
      await authApi.register(email, password);
      await authApi.login(email, password);
      const res = await authApi.me();
      set({ user: res.data, loading: false });
    } catch (err) {
      set({ error: err.response?.data?.detail || "Registration failed", loading: false });
    }
  },

  fetchMe: async () => {
    try {
      const res = await authApi.me();
      set({ user: res.data });
    } catch {
      set({ user: null });
    }
  },

  logout: () => {
    authApi.logout();
    set({ user: null });
  },
}));
