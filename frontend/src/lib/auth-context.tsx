"use client";

import { createContext, useContext, useEffect, useMemo, useState } from "react";

import { api, setAuthToken, setCompanyHeader } from "@/lib/api";
import type { Company, Membership, User } from "@/lib/types";

type AuthContextType = {
  user: User | null;
  memberships: Membership[];
  companies: Company[];
  activeCompanyId: string | null;
  token: string | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (fullName: string, email: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
  refreshMe: () => Promise<void>;
  setActiveCompanyId: (id: string | null) => void;
};

const AuthContext = createContext<AuthContextType | null>(null);

const TOKEN_KEY = "obragastos_access_token";
const COMPANY_KEY = "obragastos_active_company";

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [memberships, setMemberships] = useState<Membership[]>([]);
  const [companies, setCompanies] = useState<Company[]>([]);
  const [activeCompanyId, setActiveCompany] = useState<string | null>(null);
  const [token, setToken] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const storedToken = typeof window !== "undefined" ? localStorage.getItem(TOKEN_KEY) : null;
    const storedCompany = typeof window !== "undefined" ? localStorage.getItem(COMPANY_KEY) : null;
    if (storedToken) {
      setToken(storedToken);
      setAuthToken(storedToken);
    }
    if (storedCompany) {
      setActiveCompany(storedCompany);
      setCompanyHeader(storedCompany);
    }
    setLoading(false);
  }, []);

  const refreshMe = async () => {
    if (!token) return;
    let currentToken = token;
    try {
      const meRes = await api.get("/api/auth/me");
      setUser(meRes.data.user);
      setMemberships(meRes.data.memberships || []);
    } catch {
      const refreshRes = await api.post("/api/auth/refresh");
      currentToken = refreshRes.data.access_token;
      setToken(currentToken);
      setAuthToken(currentToken);
      localStorage.setItem(TOKEN_KEY, currentToken);
      const meRes = await api.get("/api/auth/me");
      setUser(meRes.data.user);
      setMemberships(meRes.data.memberships || []);
    }

    const companiesRes = await api.get("/api/companies");
    setCompanies(companiesRes.data || []);

    if (!activeCompanyId && companiesRes.data?.length) {
      const defaultCompany = companiesRes.data[0].id;
      setActiveCompany(defaultCompany);
      localStorage.setItem(COMPANY_KEY, defaultCompany);
      setCompanyHeader(defaultCompany);
    }
  };

  useEffect(() => {
    if (!token) return;
    refreshMe().catch(() => {
      setUser(null);
      setMemberships([]);
      setCompanies([]);
    });
  }, [token]);

  const login = async (email: string, password: string) => {
    const res = await api.post("/api/auth/login", { email, password });
    const nextToken = res.data.access_token;
    setToken(nextToken);
    setAuthToken(nextToken);
    localStorage.setItem(TOKEN_KEY, nextToken);
    await refreshMe();
  };

  const register = async (fullName: string, email: string, password: string) => {
    await api.post("/api/auth/register", { full_name: fullName, email, password });
    await login(email, password);
  };

  const logout = async () => {
    if (token) await api.post("/api/auth/logout");
    setToken(null);
    setAuthToken(null);
    setCompanyHeader(null);
    setUser(null);
    setMemberships([]);
    setCompanies([]);
    setActiveCompany(null);
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(COMPANY_KEY);
  };

  const setActiveCompanyId = (id: string | null) => {
    setActiveCompany(id);
    setCompanyHeader(id);
    if (id) localStorage.setItem(COMPANY_KEY, id);
    else localStorage.removeItem(COMPANY_KEY);
  };

  const value = useMemo(
    () => ({
      user,
      memberships,
      companies,
      activeCompanyId,
      token,
      loading,
      login,
      register,
      logout,
      refreshMe,
      setActiveCompanyId
    }),
    [user, memberships, companies, activeCompanyId, token, loading]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
