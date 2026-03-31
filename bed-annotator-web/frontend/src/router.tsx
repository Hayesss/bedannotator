import { createContext, useContext, useEffect, useMemo, useState } from "react";
import { ProtectedRoute } from "./components/ProtectedRoute";
import { JobDetailPage } from "./pages/JobDetailPage";
import { JobsPage } from "./pages/JobsPage";
import { LoginPage } from "./pages/LoginPage";
import { NewJobPage } from "./pages/NewJobPage";

type RouterContextValue = {
  pathname: string;
  navigate: (to: string) => void;
};

const RouterContext = createContext<RouterContextValue | null>(null);

export function AppRouter() {
  const [pathname, setPathname] = useState(() => window.location.pathname || "/login");

  useEffect(() => {
    function handlePopState() {
      setPathname(window.location.pathname || "/login");
    }

    window.addEventListener("popstate", handlePopState);
    return () => window.removeEventListener("popstate", handlePopState);
  }, []);

  function navigate(to: string) {
    if (to === pathname) {
      return;
    }
    window.history.pushState({}, "", to);
    setPathname(to);
  }

  const value = useMemo<RouterContextValue>(() => ({ pathname, navigate }), [pathname]);

  return <RouterContext.Provider value={value}>{renderRoute(pathname)}</RouterContext.Provider>;
}

export function useRouter() {
  const value = useContext(RouterContext);
  if (value === null) {
    throw new Error("useRouter must be used inside AppRouter");
  }
  return value;
}

function renderRoute(pathname: string) {
  if (pathname === "/login" || pathname === "/") {
    return <LoginPage />;
  }

  if (pathname === "/jobs") {
    return (
      <ProtectedRoute>
        <JobsPage />
      </ProtectedRoute>
    );
  }

  if (pathname === "/jobs/new") {
    return (
      <ProtectedRoute>
        <NewJobPage />
      </ProtectedRoute>
    );
  }

  const jobMatch = pathname.match(/^\/jobs\/(\d+)$/);
  if (jobMatch) {
    return (
      <ProtectedRoute>
        <JobDetailPage jobId={Number(jobMatch[1])} />
      </ProtectedRoute>
    );
  }

  return (
    <main className="page-shell">
      <section className="panel panel-narrow">
        <p className="eyebrow">BED Annotator Web</p>
        <h1>{"\u9875\u9762\u4e0d\u5b58\u5728"}</h1>
      </section>
    </main>
  );
}
