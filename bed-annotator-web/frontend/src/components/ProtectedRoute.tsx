import { useEffect, type ReactNode } from "react";
import { useSession } from "../lib/session";
import { useRouter } from "../router";

export function ProtectedRoute({ children }: { children: ReactNode }) {
  const { currentUser, error, isLoading } = useSession();
  const { navigate, pathname } = useRouter();

  useEffect(() => {
    if (!isLoading && error === null && currentUser === null && pathname !== "/login") {
      navigate("/login");
    }
  }, [currentUser, error, isLoading, navigate, pathname]);

  if (isLoading) {
    return (
      <main className="page-shell">
        <section className="panel panel-narrow">
          <p className="eyebrow">BED Annotator Web</p>
          <h1>{"\u6b63\u5728\u68c0\u67e5\u767b\u5f55\u72b6\u6001"}</h1>
        </section>
      </main>
    );
  }

  if (currentUser === null) {
    if (error !== null) {
      return (
        <main className="page-shell">
          <section className="panel panel-narrow">
            <p className="eyebrow">BED Annotator Web</p>
            <h1>{"\u4f1a\u8bdd\u4e0d\u53ef\u7528"}</h1>
            <p className="form-error">{error}</p>
          </section>
        </main>
      );
    }
    return null;
  }

  return <>{children}</>;
}
