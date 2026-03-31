import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import { ApiError, login as loginRequest, logout as logoutRequest, me as meRequest } from "./api";
import type { UserSession } from "./types";

type SessionContextValue = {
  currentUser: UserSession | null;
  isLoading: boolean;
  error: string | null;
  login: (username: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
  refresh: () => Promise<void>;
};

const SessionContext = createContext<SessionContextValue | null>(null);

export function SessionProvider({ children }: { children: ReactNode }) {
  const [currentUser, setCurrentUser] = useState<UserSession | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function refresh() {
    try {
      const user = await meRequest();
      setCurrentUser(user);
      setError(null);
    } catch (cause) {
      if (cause instanceof ApiError && cause.status === 401) {
        setCurrentUser(null);
        setError(null);
        return;
      }
      setCurrentUser(null);
      setError("\u4f1a\u8bdd\u72b6\u6001\u52a0\u8f7d\u5931\u8d25\uff0c\u8bf7\u7a0d\u540e\u5237\u65b0\u9875\u9762\u91cd\u8bd5\u3002");
    }
  }

  async function login(username: string, password: string) {
    const user = await loginRequest(username, password);
    setCurrentUser(user);
    setError(null);
  }

  async function logout() {
    await logoutRequest();
    setCurrentUser(null);
    setError(null);
  }

  useEffect(() => {
    void (async () => {
      try {
        await refresh();
      } finally {
        setIsLoading(false);
      }
    })();
  }, []);

  const value = useMemo<SessionContextValue>(
    () => ({
      currentUser,
      isLoading,
      error,
      login,
      logout,
      refresh,
    }),
    [currentUser, error, isLoading],
  );

  return <SessionContext.Provider value={value}>{children}</SessionContext.Provider>;
}

export function useSession() {
  const value = useContext(SessionContext);
  if (value === null) {
    throw new Error("useSession must be used inside SessionProvider");
  }
  return value;
}
