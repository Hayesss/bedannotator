import { useEffect, useState } from "react";
import { LoginForm } from "../components/LoginForm";
import { ApiError } from "../lib/api";
import { useSession } from "../lib/session";
import { useRouter } from "../router";

export function LoginPage() {
  const { currentUser, login } = useSession();
  const { navigate } = useRouter();
  const [error, setError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    if (currentUser !== null) {
      navigate("/jobs");
    }
  }, [currentUser, navigate]);

  if (currentUser !== null) {
    return null;
  }

  async function handleLogin(username: string, password: string) {
    setIsSubmitting(true);
    setError(null);
    try {
      await login(username, password);
      navigate("/jobs");
    } catch (cause) {
      if (cause instanceof ApiError && cause.status === 401) {
        setError("\u7528\u6237\u540d\u6216\u5bc6\u7801\u4e0d\u6b63\u786e\u3002");
      } else {
        setError("\u767b\u5f55\u8bf7\u6c42\u5931\u8d25\uff0c\u8bf7\u7a0d\u540e\u91cd\u8bd5\u3002");
      }
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <main className="page-shell">
      <section className="panel panel-narrow">
        <p className="eyebrow">BED Annotator Web</p>
        <h1>{"\u767b\u5f55\u8d26\u6237"}</h1>
        <p className="lede">{"\u767b\u5f55\u540e\u5373\u53ef\u4e0a\u4f20 BED \u4e0e GTF/GFF3 \u6587\u4ef6\uff0c\u521b\u5efa\u6ce8\u91ca\u4efb\u52a1\u5e76\u67e5\u770b\u7ed3\u679c\u9884\u89c8\u3002"}</p>
        <LoginForm onSubmit={handleLogin} isSubmitting={isSubmitting} error={error} />
      </section>
    </main>
  );
}
