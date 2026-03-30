import type { FormEvent } from "react";

export default function App() {
  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
  }

  return (
    <main className="shell">
      <section className="login-panel" aria-label="Login shell">
        <p className="eyebrow">BED Annotator Web</p>
        <h1>Sign in to continue</h1>
        <p className="lede">
          Workspace bootstrap only. Annotation workflows are not wired up yet.
        </p>
        <form className="login-form" onSubmit={handleSubmit}>
          <label>
            <span>Email</span>
            <input
              id="email"
              type="email"
              name="email"
              autoComplete="username"
              placeholder="you@example.com"
            />
          </label>
          <label>
            <span>Password</span>
            <input
              id="password"
              type="password"
              name="password"
              autoComplete="current-password"
              placeholder="Enter your password"
            />
          </label>
          <button type="submit">Continue</button>
        </form>
      </section>
    </main>
  );
}
