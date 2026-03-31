import { SessionProvider } from "./lib/session";
import { AppRouter } from "./router";

export default function App() {
  return (
    <SessionProvider>
      <AppRouter />
    </SessionProvider>
  );
}
