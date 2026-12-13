import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import { LockKeyhole, Mail } from "lucide-react";
import { useAuth } from "../contexts/AuthContext";
import { AuthInput } from "../components/auth/AuthInput";
import { AuthLayout, AuthMessage } from "../components/auth/AuthLayout";
import { PrimaryButton } from "../components/auth/PrimaryButton";

export function RegisterPage() {
  const { register } = useAuth();
  const navigate = useNavigate();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [error, setError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");

    if (password !== confirmPassword) {
      setError("As senhas não coincidem.");
      return;
    }

    setIsSubmitting(true);

    try {
      await register({ email, password });
      navigate("/login", {
        state: {
          message: "Conta criada com sucesso. Faça login para continuar.",
        },
      });
    } catch {
      setError(
        "Não foi possível criar sua conta. Verifique os dados ou tente outro e-mail.",
      );
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <AuthLayout
      title="Crie sua conta"
      subtitle="Comece a utilizar seu assistente corporativo."
      footer={
        <>
          Já possui uma conta?{" "}
          <Link
            to="/login"
            className="font-medium text-brand transition-colors hover:text-brand-hover"
          >
            Entrar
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
          placeholder="Mínimo de 8 caracteres"
          autoComplete="new-password"
          icon={LockKeyhole}
          minLength={8}
          required
        />

        <AuthInput
          id="confirmPassword"
          label="Confirmar senha"
          type="password"
          value={confirmPassword}
          onChange={setConfirmPassword}
          placeholder="Repita sua senha"
          autoComplete="new-password"
          icon={LockKeyhole}
          required
        />

        {error && <AuthMessage tone="error">{error}</AuthMessage>}

        <PrimaryButton isLoading={isSubmitting} loadingLabel="Criando conta...">
          Criar conta
        </PrimaryButton>
      </form>
    </AuthLayout>
  );
}
