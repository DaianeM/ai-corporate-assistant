import { useState, type FormEvent } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { LockKeyhole, Mail } from "lucide-react";
import { useAuth } from "../contexts/AuthContext";
import { AuthInput } from "../components/auth/AuthInput";
import { AuthLayout, AuthMessage } from "../components/auth/AuthLayout";
import { PrimaryButton } from "../components/auth/PrimaryButton";

function readSuccessMessage(state: unknown): string {
  if (
    typeof state === "object" &&
    state !== null &&
    "message" in state &&
    typeof state.message === "string"
  ) {
    return state.message;
  }

  return "";
}

export function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const successMessage = readSuccessMessage(location.state);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setIsSubmitting(true);

    try {
      await login({ email, password });
      navigate("/");
    } catch {
      setError("Não foi possível entrar. Verifique seu e-mail e sua senha.");
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <AuthLayout
      title="Bem-vindo de volta"
      subtitle="Acesse sua conta para continuar."
      footer={
        <>
          Ainda não tem uma conta?{" "}
          <Link
            to="/register"
            className="font-medium text-brand transition-colors hover:text-brand-hover"
          >
            Criar conta
          </Link>
        </>
      }
    >
      <form onSubmit={handleSubmit} className="space-y-5">
        <AuthInput
          id="email"
          label="E-mail"
          type="email"
          value={email}
          onChange={setEmail}
          placeholder="seu@email.com"
          autoComplete="email"
          icon={Mail}
          required
        />

        <AuthInput
          id="password"
          label="Senha"
          type="password"
          value={password}
          onChange={setPassword}
          placeholder="Sua senha"
          autoComplete="current-password"
          icon={LockKeyhole}
          required
        />

        {successMessage && !error && (
          <AuthMessage tone="success">{successMessage}</AuthMessage>
        )}

        {error && <AuthMessage tone="error">{error}</AuthMessage>}

        <PrimaryButton isLoading={isSubmitting} loadingLabel="Entrando...">
          Entrar
        </PrimaryButton>
      </form>
    </AuthLayout>
  );
}
