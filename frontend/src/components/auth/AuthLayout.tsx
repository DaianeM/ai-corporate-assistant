import type { ReactNode } from "react";
import { Bot } from "lucide-react";

interface AuthLayoutProps {
  title: string;
  subtitle: string;
  children: ReactNode;
  footer: ReactNode;
}

export function AuthLayout({
  title,
  subtitle,
  children,
  footer,
}: AuthLayoutProps) {
  return (
    <main className="auth-backdrop relative flex min-h-dvh">
      <div aria-hidden="true" className="pointer-events-none absolute inset-0 overflow-hidden">
        <div className="auth-orb auth-orb-a" />
        <div className="auth-orb auth-orb-b" />
        <div className="auth-ring" />
        <div className="auth-ring-small" />
      </div>

      <div className="relative z-10 mx-auto flex w-full max-w-6xl flex-1 items-center justify-center gap-16 px-4 py-8 sm:px-6 lg:justify-between lg:px-16 lg:py-12">
        <div className="hidden max-w-md lg:block">
          <div className="mb-8 flex items-center gap-3">
            <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-brand text-white">
              <Bot size={22} />
            </div>
            <p className="text-lg font-semibold text-white">Corporate AI</p>
          </div>

          <p className="text-3xl font-semibold leading-snug tracking-tight text-white">
            Conhecimento corporativo, respostas inteligentes.
          </p>
        </div>

        <section className="w-full max-w-[420px] rounded-2xl border border-white/70 bg-white p-6 shadow-[0_24px_60px_rgb(8_20_28/0.35)] sm:p-8">
          <div className="mb-8 text-center">
            <div className="mx-auto mb-4 flex h-11 w-11 items-center justify-center rounded-xl bg-brand text-white lg:hidden">
              <Bot size={22} />
            </div>

            <p className="text-sm font-semibold tracking-wide text-ink lg:hidden">
              Corporate AI
            </p>

            <h1 className="mt-3 text-2xl font-semibold tracking-tight text-ink lg:mt-0">
              {title}
            </h1>

            <p className="mt-2 text-sm leading-6 text-muted">{subtitle}</p>
          </div>

          {children}

          <div className="mt-6 text-center text-sm text-muted">{footer}</div>
        </section>
      </div>
    </main>
  );
}

interface AuthMessageProps {
  tone: "error" | "success";
  children: string;
}

export function AuthMessage({ tone, children }: AuthMessageProps) {
  const isError = tone === "error";

  return (
    <p
      role={isError ? "alert" : "status"}
      className={`break-words rounded-lg px-3 py-2.5 text-sm leading-5 ${
        isError
          ? "border border-red-100 bg-red-50 text-red-700"
          : "border border-success/20 bg-success/10 text-success"
      }`}
    >
      {children}
    </p>
  );
}
