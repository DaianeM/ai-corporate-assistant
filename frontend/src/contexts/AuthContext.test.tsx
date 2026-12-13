import "@testing-library/jest-dom/vitest";
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { AxiosError } from "axios";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import App from "../App";
import { AuthProvider, useAuth } from "./AuthContext";
import { tokenService } from "../services/tokenService";
import type { User } from "../types/api";

vi.mock("../services/authService", () => ({
  authService: {
    login: vi.fn(),
    register: vi.fn(),
    me: vi.fn(),
  },
}));

vi.mock("../services/conversationService", () => ({
  conversationService: {
    list: vi.fn().mockResolvedValue([]),
    create: vi.fn(),
    sendMessage: vi.fn(),
    getMessages: vi.fn(),
  },
}));

import { authService } from "../services/authService";

const mockedAuth = vi.mocked(authService);

function unauthorizedError(): AxiosError {
  const error = new AxiosError("Invalid or expired token.");
  error.response = {
    status: 401,
    statusText: "Unauthorized",
    headers: {},
    config: { headers: {} },
    data: { detail: "Invalid or expired token." },
  } as AxiosError["response"];

  return error;
}

function networkError(): AxiosError {
  return new AxiosError("Network Error", "ERR_NETWORK");
}

function SessionProbe() {
  const { user, isAuthenticated, isInitializing, login, logout } = useAuth();

  return (
    <div>
      <span data-testid="email">{user?.email ?? ""}</span>
      <span data-testid="user-id">{user?.id ?? ""}</span>
      <span data-testid="auth">{String(isAuthenticated)}</span>
      <span data-testid="loading">{String(isInitializing)}</span>
      <button
        type="button"
        onClick={() => {
          void login({
            email: "ada@example.com",
            password: "senha1234",
          });
        }}
      >
        Entrar no teste
      </button>
      <button type="button" onClick={logout}>
        Sair do teste
      </button>
    </div>
  );
}

function renderSession() {
  return render(
    <AuthProvider>
      <SessionProbe />
    </AuthProvider>,
  );
}

function renderApp(path: string) {
  window.history.pushState({}, "", path);

  return render(
    <AuthProvider>
      <App />
    </AuthProvider>,
  );
}

describe("sessão autenticada", () => {
  afterEach(() => {
    cleanup();
  });

  beforeEach(() => {
    localStorage.clear();
    mockedAuth.login.mockReset();
    mockedAuth.register.mockReset();
    mockedAuth.me.mockReset();

    Object.defineProperty(window, "matchMedia", {
      writable: true,
      configurable: true,
      value: (query: string) => ({
        matches: query.includes("min-width: 1024px"),
        media: query,
        onchange: null,
        addListener: () => undefined,
        removeListener: () => undefined,
        addEventListener: () => undefined,
        removeEventListener: () => undefined,
        dispatchEvent: () => false,
      }),
    });
  });

  it("preenche os dados do usuário no login", async () => {
    mockedAuth.login.mockResolvedValue({
      access_token: "new-token",
      token_type: "bearer",
    });
    mockedAuth.me.mockResolvedValue({
      id: "user-2",
      email: "ada@example.com",
    });

    renderSession();

    fireEvent.click(screen.getByRole("button", { name: "Entrar no teste" }));

    await waitFor(() => {
      expect(screen.getByTestId("email")).toHaveTextContent("ada@example.com");
    });

    expect(screen.getByTestId("user-id")).toHaveTextContent("user-2");
    expect(screen.getByTestId("auth")).toHaveTextContent("true");
    expect(tokenService.get()).toBe("new-token");
    expect(mockedAuth.me).toHaveBeenCalledTimes(1);
  });

  it("recupera o usuário via /auth/me ao atualizar a página", async () => {
    tokenService.save("saved-token");

    let resolveMe: (user: User) => void = () => undefined;
    mockedAuth.me.mockReturnValue(
      new Promise((resolve) => {
        resolveMe = resolve;
      }),
    );

    renderApp("/");

    expect(screen.getByRole("status")).toHaveTextContent("Carregando sessão...");
    expect(
      screen.queryByRole("heading", { name: "Bem-vindo de volta" }),
    ).not.toBeInTheDocument();

    resolveMe({
      id: "user-1",
      email: "ada@example.com",
    });

    expect(await screen.findByText("ada@example.com")).toBeInTheDocument();
    expect(screen.getByText("A", { selector: "div" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Sair" })).toBeInTheDocument();
    expect(
      screen.queryByRole("heading", { name: "Bem-vindo de volta" }),
    ).not.toBeInTheDocument();
    expect(mockedAuth.me).toHaveBeenCalledTimes(1);
    expect(tokenService.get()).toBe("saved-token");
  });

  it("encerra a sessão quando o token é inválido", async () => {
    tokenService.save("expired-token");
    mockedAuth.me.mockRejectedValue(unauthorizedError());

    renderApp("/");

    expect(screen.getByRole("status")).toBeInTheDocument();
    expect(
      await screen.findByRole("heading", { name: "Bem-vindo de volta" }),
    ).toBeInTheDocument();
    expect(
      screen.queryByRole("button", { name: "Nova conversa" }),
    ).not.toBeInTheDocument();
    expect(tokenService.get()).toBeNull();
  });

  it("limpa usuário e token no logout", async () => {
    tokenService.save("saved-token");
    mockedAuth.me.mockResolvedValue({
      id: "user-1",
      email: "ada@example.com",
    });

    renderApp("/");

    expect(await screen.findByText("ada@example.com")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "Sair" }));

    expect(
      await screen.findByRole("heading", { name: "Bem-vindo de volta" }),
    ).toBeInTheDocument();
    expect(screen.queryByText("ada@example.com")).not.toBeInTheDocument();
    expect(tokenService.get()).toBeNull();
  });

  it("impede o acesso às rotas protegidas sem autenticação", () => {
    renderApp("/");

    expect(
      screen.getByRole("heading", { name: "Bem-vindo de volta" }),
    ).toBeInTheDocument();
    expect(
      screen.queryByRole("button", { name: "Nova conversa" }),
    ).not.toBeInTheDocument();
    expect(mockedAuth.me).not.toHaveBeenCalled();
  });

  it("mantém o token quando a rede falha ao recuperar a sessão", async () => {
    tokenService.save("saved-token");
    mockedAuth.me.mockRejectedValue(networkError());

    renderApp("/");

    expect(
      await screen.findByRole("button", { name: "Nova conversa" }),
    ).toBeInTheDocument();
    expect(
      screen.queryByRole("heading", { name: "Bem-vindo de volta" }),
    ).not.toBeInTheDocument();
    expect(tokenService.get()).toBe("saved-token");
  });

  it("ignora a resposta de /auth/me que chega depois do logout", async () => {
    tokenService.save("saved-token");

    let resolveMe: (user: User) => void = () => undefined;
    mockedAuth.me.mockReturnValue(
      new Promise((resolve) => {
        resolveMe = resolve;
      }),
    );

    renderSession();

    expect(screen.getByTestId("loading")).toHaveTextContent("true");

    fireEvent.click(screen.getByRole("button", { name: "Sair do teste" }));

    resolveMe({
      id: "user-1",
      email: "ada@example.com",
    });

    await waitFor(() => {
      expect(screen.getByTestId("loading")).toHaveTextContent("false");
    });

    expect(screen.getByTestId("email")).toHaveTextContent("");
    expect(screen.getByTestId("auth")).toHaveTextContent("false");
    expect(tokenService.get()).toBeNull();
  });
});
