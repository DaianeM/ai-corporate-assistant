import {
  createContext,
  useContext,
  useEffect,
  useRef,
  useState,
  type ReactNode,
} from "react";
import axios from "axios";

import { authService } from "../services/authService";
import { tokenService } from "../services/tokenService";

import type { LoginRequest, RegisterRequest, User } from "../types/api";

interface AuthContextData {
  isAuthenticated: boolean;
  isInitializing: boolean;
  user: User | null;
  login: (data: LoginRequest) => Promise<void>;
  register: (data: RegisterRequest) => Promise<User>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextData | undefined>(undefined);

interface AuthProviderProps {
  children: ReactNode;
}

function isUnauthorized(error: unknown): boolean {
  return axios.isAxiosError(error) && error.response?.status === 401;
}

let activeSessionRequest: Promise<User> | null = null;

function requestCurrentUser(): Promise<User> {
  if (activeSessionRequest) {
    return activeSessionRequest;
  }

  activeSessionRequest = authService.me().finally(() => {
    activeSessionRequest = null;
  });

  return activeSessionRequest;
}

export function AuthProvider({ children }: AuthProviderProps) {
  const sessionRequestRef = useRef(0);
  const [isAuthenticated, setIsAuthenticated] = useState(() =>
    Boolean(tokenService.get()),
  );
  const [isInitializing, setIsInitializing] = useState(() =>
    Boolean(tokenService.get()),
  );
  const [user, setUser] = useState<User | null>(null);

  useEffect(() => {
    const token = tokenService.get();

    if (!token) {
      return;
    }

    const requestId = ++sessionRequestRef.current;

    void requestCurrentUser().then(
      (currentUser) => {
        if (sessionRequestRef.current !== requestId) {
          return;
        }

        setUser(currentUser);
        setIsAuthenticated(true);
        setIsInitializing(false);
      },
      (error: unknown) => {
        if (sessionRequestRef.current !== requestId) {
          return;
        }

        if (isUnauthorized(error)) {
          tokenService.remove();
          setUser(null);
          setIsAuthenticated(false);
        }

        setIsInitializing(false);
      },
    );

    return () => {
      sessionRequestRef.current += 1;
    };
  }, []);

  async function login(data: LoginRequest): Promise<void> {
    const requestId = ++sessionRequestRef.current;
    const response = await authService.login(data);

    if (sessionRequestRef.current !== requestId) {
      return;
    }

    tokenService.save(response.access_token);

    try {
      const currentUser = await authService.me();

      if (sessionRequestRef.current !== requestId) {
        return;
      }

      setUser(currentUser);
      setIsAuthenticated(true);
    } catch (error: unknown) {
      if (sessionRequestRef.current !== requestId) {
        return;
      }

      if (isUnauthorized(error)) {
        tokenService.remove();
        setUser(null);
        setIsAuthenticated(false);
        throw error;
      }

      setUser({
        id: "",
        email: data.email,
      });
      setIsAuthenticated(true);
    } finally {
      if (sessionRequestRef.current === requestId) {
        setIsInitializing(false);
      }
    }
  }

  async function register(data: RegisterRequest): Promise<User> {
    return authService.register(data);
  }

  function logout(): void {
    sessionRequestRef.current += 1;
    tokenService.remove();
    setUser(null);
    setIsAuthenticated(false);
    setIsInitializing(false);
  }

  return (
    <AuthContext.Provider
      value={{
        isAuthenticated,
        isInitializing,
        user,
        login,
        register,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth(): AuthContextData {
  const context = useContext(AuthContext);

  if (!context) {
    throw new Error("useAuth must be used within an AuthProvider");
  }

  return context;
}
