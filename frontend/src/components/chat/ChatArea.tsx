import { useEffect, useLayoutEffect, useRef, useState } from "react";
import { useConversations } from "../../contexts/ConversationContext";
import { MessageContent } from "./MessageContent";
import {
  ArrowUp,
  BookOpen,
  FileText,
  Loader2,
  PanelLeft,
  ShieldCheck,
  Sparkles,
} from "lucide-react";

const suggestions = [
  {
    icon: BookOpen,
    title: "Política de férias",
    description: "Como funcionam as férias dos colaboradores?",
    prompt: "Como funciona a política de férias da empresa?",
  },
  {
    icon: ShieldCheck,
    title: "Benefícios",
    description: "Quais benefícios a empresa oferece?",
    prompt: "Quais são os benefícios oferecidos pela empresa?",
  },
  {
    icon: FileText,
    title: "Procedimentos internos",
    description: "Encontre orientações e políticas internas.",
    prompt: "Quais são os principais procedimentos internos?",
  },
];

interface ChatAreaProps {
  isSidebarOpen: boolean;
  onOpenSidebar: () => void;
}

export function ChatArea({ isSidebarOpen, onOpenSidebar }: ChatAreaProps) {
  const { composerResetId } = useConversations();

  return (
    <ChatSession
      key={composerResetId}
      isSidebarOpen={isSidebarOpen}
      onOpenSidebar={onOpenSidebar}
    />
  );
}

function ChatSession({ isSidebarOpen, onOpenSidebar }: ChatAreaProps) {
  const {
    messages,
    isLoadingMessages,
    messagesError,
    isSending,
    sendError,
    sendMessage,
    retryLoadMessages,
  } = useConversations();

  const [message, setMessage] = useState("");
  const messagesEndRef = useRef<HTMLDivElement | null>(null);
  const textareaRef = useRef<HTMLTextAreaElement | null>(null);
  const isHistoryBlocked = Boolean(messagesError) && messages.length === 0;
  const canSend =
    Boolean(message.trim()) &&
    !isSending &&
    !isLoadingMessages &&
    !isHistoryBlocked;
  const showEmptyState =
    !isLoadingMessages && !isHistoryBlocked && messages.length === 0;

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: "smooth",
      block: "end",
    });
  }, [messages, isSending]);

  useLayoutEffect(() => {
    const element = textareaRef.current;

    if (!element) return;

    element.style.height = "auto";
    element.style.height = `${Math.min(element.scrollHeight, 168)}px`;
  }, [message]);

  async function handleSendMessage() {
    const content = message.trim();

    if (!content || isSending || isLoadingMessages || isHistoryBlocked) return;

    setMessage("");

    const result = await sendMessage(content);

    if (!result.ok && result.restore) {
      setMessage(content);
    }
  }

  return (
    <div className="flex h-full min-h-0 min-w-0 flex-1 flex-col bg-canvas">
      <header className="flex h-16 shrink-0 items-center gap-3 border-b border-line bg-white px-4 sm:px-6">
        <button
          type="button"
          onClick={onOpenSidebar}
          aria-label="Abrir menu"
          className={`h-10 w-10 shrink-0 items-center justify-center rounded-lg text-muted transition-colors hover:bg-highlight hover:text-ink focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand/40 ${
            isSidebarOpen ? "hidden" : "flex"
          }`}
        >
          <PanelLeft size={18} />
        </button>

        <div className="min-w-0 flex-1">
          <h2 className="truncate text-sm font-semibold text-ink">
            Assistente corporativo
          </h2>
          <p className="truncate text-xs text-muted">
            Base de conhecimento interna
          </p>
        </div>

        <div className="flex shrink-0 items-center gap-2 rounded-full border border-success/20 bg-success/10 px-2.5 py-1.5">
          <span className="h-1.5 w-1.5 shrink-0 rounded-full bg-success" />
          <span className="hidden text-xs font-medium text-success min-[380px]:inline">
            Sistema disponível
          </span>
        </div>
      </header>

      <main className="flex min-h-0 flex-1 flex-col overflow-y-auto">
        <div
          className={`mx-auto flex w-full max-w-3xl flex-1 flex-col px-4 py-8 sm:px-6 ${
            showEmptyState ? "justify-center" : ""
          }`}
        >
          {isLoadingMessages ? (
            <div
              role="status"
              className="flex flex-col items-center justify-center py-16 text-sm text-muted"
            >
              <Loader2 size={22} className="mb-3 animate-spin text-brand" />
              Carregando mensagens...
            </div>
          ) : isHistoryBlocked ? (
            <div className="mx-auto max-w-md py-16 text-center">
              <p
                role="alert"
                className="rounded-xl border border-red-100 bg-red-50 px-4 py-3 text-sm leading-6 text-red-700"
              >
                {messagesError}
              </p>
              <button
                type="button"
                onClick={retryLoadMessages}
                className="mt-4 h-10 rounded-lg bg-brand px-4 text-sm font-medium text-white transition-colors hover:bg-brand-hover focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand/40"
              >
                Tentar novamente
              </button>
            </div>
          ) : showEmptyState ? (
            <>
              <div className="mb-8 text-center">
                <div className="mx-auto mb-5 flex h-12 w-12 items-center justify-center rounded-xl bg-highlight text-brand">
                  <Sparkles size={22} />
                </div>

                <h1 className="text-2xl font-semibold tracking-tight text-ink sm:text-[1.75rem]">
                  Como posso ajudar?
                </h1>

                <p className="mx-auto mt-3 max-w-md text-sm leading-6 text-muted">
                  Consulte informações, políticas e procedimentos internos da
                  empresa.
                </p>
              </div>

              <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
                {suggestions.map((suggestion) => {
                  const Icon = suggestion.icon;

                  return (
                    <button
                      key={suggestion.title}
                      type="button"
                      onClick={() => setMessage(suggestion.prompt)}
                      className="min-h-24 min-w-0 rounded-xl border border-line bg-white p-4 text-left transition-colors hover:border-brand/30 hover:bg-highlight/40 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand/40"
                    >
                      <Icon size={18} className="mb-3 text-brand" />

                      <h3 className="text-sm font-semibold text-ink">
                        {suggestion.title}
                      </h3>

                      <p className="mt-1 text-xs leading-5 text-muted">
                        {suggestion.description}
                      </p>
                    </button>
                  );
                })}
              </div>
            </>
          ) : (
            <div className="space-y-4">
              {messages.map((chatMessage) => {
                const isUser = chatMessage.role === "user";

                return (
                  <div
                    key={chatMessage.id}
                    className={`flex ${isUser ? "justify-end" : "justify-start"}`}
                  >
                    <div
                      className={`max-w-[min(85%,40rem)] rounded-xl px-4 py-3 text-sm leading-6 ${
                        isUser
                          ? "bg-brand text-white"
                          : "border border-line bg-white text-ink"
                      }`}
                    >
                      <MessageContent
                        content={chatMessage.content}
                        role={chatMessage.role}
                      />
                    </div>
                  </div>
                );
              })}

              {isSending && (
                <div className="flex justify-start">
                  <div className="flex items-center gap-2 rounded-xl border border-line bg-white px-4 py-3 text-sm text-muted">
                    <Loader2 size={15} className="animate-spin text-brand" />
                    <span>Consultando a base de conhecimento...</span>
                  </div>
                </div>
              )}

              <div ref={messagesEndRef} />
            </div>
          )}
        </div>
      </main>

      <div className="shrink-0 px-4 pt-2 pb-4 sm:px-6 sm:pb-5">
        <div className="mx-auto w-full max-w-3xl">
          <div className="rounded-2xl border border-line bg-white p-3 transition-colors focus-within:border-brand focus-within:ring-2 focus-within:ring-brand/15">
            <textarea
              ref={textareaRef}
              value={message}
              onChange={(event) => setMessage(event.target.value)}
              placeholder="Pergunte sobre políticas, benefícios ou procedimentos..."
              rows={2}
              disabled={isLoadingMessages || isHistoryBlocked}
              className="max-h-42 min-h-16 w-full resize-none border-0 bg-transparent px-2 py-1.5 text-sm leading-6 text-ink outline-none placeholder:text-muted disabled:cursor-not-allowed disabled:opacity-60"
              onKeyDown={(event) => {
                if (event.key === "Enter" && !event.shiftKey) {
                  event.preventDefault();
                  void handleSendMessage();
                }
              }}
            />

            {sendError && (
              <p
                role="alert"
                className="mx-2 mb-2 rounded-lg border border-red-100 bg-red-50 px-3 py-2 text-sm text-red-700"
              >
                {sendError}
              </p>
            )}

            <div className="flex items-end justify-between gap-3 px-2 pt-1">
              <p className="min-w-0 flex-1 pb-1.5 text-xs leading-5 text-muted">
                Respostas baseadas nos documentos da empresa.
              </p>

              <button
                type="button"
                onClick={() => void handleSendMessage()}
                disabled={!canSend}
                className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-brand text-white transition-colors hover:bg-brand-hover focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand/40 disabled:cursor-not-allowed disabled:opacity-40"
                aria-label="Enviar mensagem"
              >
                {isSending ? (
                  <Loader2 size={18} className="animate-spin" />
                ) : (
                  <ArrowUp size={18} />
                )}
              </button>
            </div>
          </div>

          <p className="mt-3 text-center text-xs leading-5 text-muted">
            As respostas podem conter imprecisões. Consulte os documentos
            oficiais quando necessário.
          </p>
        </div>
      </div>
    </div>
  );
}
