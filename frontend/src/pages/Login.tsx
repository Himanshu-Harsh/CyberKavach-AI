import { FormEvent, useState } from "react";
import { useTranslation } from "react-i18next";
import { api, setToken } from "../services/api";
import type { Officer } from "../types";

export function Login({ onLogin }: { onLogin: (officer: Officer) => void }) {
  const { t } = useTranslation();
  const [badge, setBadge] = useState("CK-ADMIN");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  async function submit(event: FormEvent) {
    event.preventDefault();
    setError("");
    try {
      const result = await api.login(badge, password);
      setToken(result.access_token);
      onLogin(result.officer);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Login failed");
    }
  }

  return (
    <div className="flex min-h-screen items-center justify-center">
      <form className="panel w-full max-w-md" onSubmit={submit}>
        <h1 className="text-2xl font-bold text-kavach-cyan">{t("login")}</h1>
        <label className="mt-6 block text-sm">Badge number</label>
        <input className="field mt-2" value={badge} onChange={(event) => setBadge(event.target.value)} />
        <label className="mt-4 block text-sm">Password</label>
        <input className="field mt-2" type="password" value={password} onChange={(event) => setPassword(event.target.value)} />
        {error && <p className="mt-3 text-sm text-kavach-danger">{error}</p>}
        <button className="btn mt-6 w-full">Login</button>
      </form>
    </div>
  );
}
