import { useState, type FormEvent } from "react";

type LoginFormProps = {
  onSubmit: (username: string, password: string) => Promise<void>;
  isSubmitting: boolean;
  error: string | null;
};

export function LoginForm({ onSubmit, isSubmitting, error }: LoginFormProps) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    await onSubmit(username.trim(), password);
  }

  return (
    <form className="stack-form" onSubmit={handleSubmit}>
      <label>
        <span>{"\u7528\u6237\u540d"}</span>
        <input value={username} onChange={(event) => setUsername(event.target.value)} autoComplete="username" />
      </label>
      <label>
        <span>{"\u5bc6\u7801"}</span>
        <input
          type="password"
          value={password}
          onChange={(event) => setPassword(event.target.value)}
          autoComplete="current-password"
        />
      </label>
      {error ? <p className="form-error">{error}</p> : null}
      <button type="submit" disabled={isSubmitting}>
        {isSubmitting ? "\u767b\u5f55\u4e2d..." : "\u767b\u5f55"}
      </button>
    </form>
  );
}
