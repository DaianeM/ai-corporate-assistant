import { useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  Bot,
  Loader2,
  LogOut,
  MessageSquare,
  PanelLeftClose,
  Plus,
  Search,
  UserRound,
  X,
} from "lucide-react";
import { useAuth } from "../../contexts/AuthContext";
import { useConversations } from "../../contexts/ConversationContext";
import type { ConversationListItem } from "../../types/api";

interface SidebarProps {
  isOpen: boolean;
  onClose: () => void;
}

interface ConversationGroup {
  label: string;
  items: ConversationListItem[];
}

function formatConversationDate(value: string): string {
  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return "Anteriores";
  }

  const today = new Date();
  const startOfToday = new Date(
    today.getFullYear(),
    today.getMonth(),
    today.getDate(),
  );
  const startOfDate = new Date(
    date.getFullYear(),
    date.getMonth(),
    date.getDate(),
  );
  const diffInDays = Math.round(
    (startOfToday.getTime() - startOfDate.getTime()) / 86_400_000,
  );

  if (diffInDays === 0) {
    return "Hoje";
  }

  if (diffInDays === 1) {
    return "Ontem";
  }

  return new Intl.DateTimeFormat("pt-BR", {
    day: "2-digit",
    month: "short",
  }).format(date);
}

function groupConversations(items: ConversationListItem[]): ConversationGroup[] {
  const groups: ConversationGroup[] = [];

  for (const item of items) {
    const label = formatConversationDate(item.created_at);
    const current = groups[groups.length - 1];

    if (current && current.label === label) {
      current.items.push(item);
    } else {
      groups.push({ label, items: [item] });
    }
  }

  return groups;
}

export function Sidebar({ isOpen, onClose }: SidebarProps) {
  const navigate = useNavigate();
  const { user, logout } = useAuth();
  const {
    conversations,
    selectedConversationId,
    isLoadingConversations,
    conversationsError,
    selectConversation,
    startNewConversation,
    retryLoadConversations,
  } = useConversations();

  const [isSearchOpen, setIsSearchOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState("");

  const normalizedQuery = searchQuery.trim().toLocaleLowerCase("pt-BR");
  const visibleConversations = normalizedQuery
    ? conversations.filter((conversation) =>
        conversation.title.toLocaleLowerCase("pt-BR").includes(normalizedQuery),
      )
    : conversations;
  const groups = groupConversations(visibleConversations);

  function closeOnMobile() {
    if (window.matchMedia("(max-width: 1023px)").matches) {
      onClose();
    }
  }

  function handleNewConversation() {
    startNewConversation();
    closeOnMobile();
  }

  function handleSelectConversation(conversationId: string) {
    selectConversation(conversationId);
    closeOnMobile();
  }

  function handleLogout() {
    logout();
    navigate("/login", { replace: true });
  }

  function handleClearSearch() {
    if (searchQuery) {
      setSearchQuery("");
      return;
    }

    setIsSearchOpen(false);
  }

  return (
    <aside
      className={`w-72 max-w-[85vw] min-h-0 shrink-0 flex-col overflow-hidden border-r border-white/10 bg-petroleum text-white/80 ${
        isOpen
          ? "fixed inset-y-0 left-0 z-30 flex h-dvh shadow-xl lg:static lg:z-auto lg:h-full lg:max-w-none lg:shadow-none"
          : "hidden"
      }`}
    >
      <div className="flex h-16 shrink-0 items-center justify-between border-b border-white/10 px-4">
        <div className="flex min-w-0 items-center gap-3">
          <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-brand text-white">
            <Bot size={18} />
          </div>

          <div className="min-w-0">
            <h1 className="truncate text-sm font-semibold text-white">
              Corporate AI
            </h1>
            <p className="truncate text-xs text-white/45">Knowledge Assistant</p>
          </div>
        </div>

        <button
          type="button"
          aria-label="Recolher menu"
          onClick={onClose}
          className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg text-white/50 transition-colors hover:bg-white/8 hover:text-white focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand/50"
        >
          <PanelLeftClose size={18} />
        </button>
      </div>

      <div className="shrink-0 p-4">
        <button
          type="button"
          onClick={handleNewConversation}
          className="flex h-11 w-full items-center justify-center gap-2 rounded-lg bg-brand px-4 text-sm font-medium text-white transition-colors hover:bg-brand-hover focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand/50"
        >
          <Plus size={18} />
          Nova conversa
        </button>

        {isSearchOpen ? (
          <div className="mt-3 flex h-11 items-center gap-2 rounded-lg bg-petroleum-soft px-3">
            <Search size={16} className="shrink-0 text-white/45" />
            <input
              type="search"
              value={searchQuery}
              onChange={(event) => setSearchQuery(event.target.value)}
              onKeyDown={(event) => {
                if (event.key === "Escape") {
                  setSearchQuery("");
                  setIsSearchOpen(false);
                }
              }}
              placeholder="Buscar conversas"
              aria-label="Buscar conversas"
              autoFocus
              className="h-full min-w-0 flex-1 bg-transparent text-sm text-white outline-none placeholder:text-white/40"
            />
            <button
              type="button"
              aria-label="Limpar pesquisa"
              onClick={handleClearSearch}
              className="flex h-7 w-7 shrink-0 items-center justify-center rounded-md text-white/50 transition-colors hover:text-white"
            >
              <X size={16} />
            </button>
          </div>
        ) : (
          <button
            type="button"
            onClick={() => setIsSearchOpen(true)}
            className="mt-2 flex h-11 w-full items-center gap-3 rounded-lg px-3 text-sm text-white/65 transition-colors hover:bg-white/8 hover:text-white focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand/50"
          >
            <Search size={17} />
            Buscar conversas
          </button>
        )}
      </div>

      <div className="flex min-h-0 flex-1 flex-col">
        <p className="shrink-0 px-6 pb-2 text-[11px] font-semibold tracking-[0.14em] text-white/40">
          HISTÓRICO
        </p>

        <div className="sidebar-history min-h-0 flex-1 overflow-y-auto px-4 pb-3">
        {isLoadingConversations && conversations.length === 0 ? (
          <div
            role="status"
            className="flex items-center gap-2 px-3 py-3 text-sm text-white/50"
          >
            <Loader2 size={16} className="animate-spin" />
            Carregando conversas...
          </div>
        ) : conversationsError && conversations.length === 0 ? (
          <div className="px-3 py-3">
            <p role="alert" className="text-sm leading-5 text-red-300">
              {conversationsError}
            </p>
            <button
              type="button"
              onClick={retryLoadConversations}
              className="mt-3 text-sm font-medium text-white transition-colors hover:text-highlight"
            >
              Tentar novamente
            </button>
          </div>
        ) : visibleConversations.length === 0 ? (
          <p className="px-3 py-3 text-sm leading-5 text-white/45">
            {normalizedQuery
              ? "Nenhuma conversa encontrada."
              : "Nenhuma conversa ainda."}
          </p>
        ) : (
          <div className="space-y-4">
            {conversationsError && (
              <p role="alert" className="px-3 text-xs text-red-300">
                {conversationsError}
              </p>
            )}

            {groups.map((group) => (
              <section key={group.label}>
                <p
                  className={`sticky top-0 z-10 -mx-1 mb-1 bg-petroleum px-4 py-1.5 text-[11px] font-medium text-white/40 ${
                    group.label === "Hoje" || group.label === "Ontem"
                      ? "uppercase tracking-[0.12em]"
                      : ""
                  }`}
                >
                  {group.label}
                </p>

                <div className="space-y-0.5">
                  {group.items.map((conversation) => {
                    const isSelected =
                      conversation.id === selectedConversationId;

                    return (
                      <button
                        key={conversation.id}
                        type="button"
                        onClick={() =>
                          handleSelectConversation(conversation.id)
                        }
                        aria-current={isSelected ? "true" : undefined}
                        className={`flex min-h-11 w-full items-center gap-3 rounded-lg px-3 py-2.5 text-left text-sm transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand/50 ${
                          isSelected
                            ? "bg-petroleum-soft text-white"
                            : "text-white/75 hover:bg-white/8 hover:text-white"
                        }`}
                      >
                        <MessageSquare
                          size={16}
                          className={`shrink-0 ${
                            isSelected ? "text-white/80" : "text-white/35"
                          }`}
                        />
                        <span className="truncate">{conversation.title}</span>
                      </button>
                    );
                  })}
                </div>
              </section>
            ))}
          </div>
        )}
        </div>
      </div>

      <div className="shrink-0 border-t border-white/10 p-4">
        <div className="mb-1 flex min-h-11 items-center gap-3 px-3">
          <div
            className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-brand text-sm font-semibold text-white"
            aria-hidden="true"
          >
            {user?.email ? (
              user.email.charAt(0).toUpperCase()
            ) : (
              <UserRound size={18} />
            )}
          </div>

          {user?.email ? (
            <p className="min-w-0 truncate text-sm text-white/90">
              {user.email}
            </p>
          ) : null}
        </div>

        <button
          type="button"
          onClick={handleLogout}
          className="flex h-11 w-full items-center gap-3 rounded-lg px-3 text-sm text-white/80 transition-colors hover:bg-white/8 hover:text-white focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand/50"
        >
          <span className="flex h-9 w-9 shrink-0 items-center justify-center">
            <LogOut size={18} />
          </span>
          Sair
        </button>
      </div>
    </aside>
  );
}
