import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useRef,
  useState,
  type ReactNode,
} from "react";

import { conversationService } from "../services/conversationService";
import type { ConversationListItem, Message } from "../types/api";

type SendMessageResult =
  | { ok: true }
  | { ok: false; restore: boolean };

interface ConversationContextData {
  conversations: ConversationListItem[];
  selectedConversationId: string | null;
  messages: Message[];
  isLoadingConversations: boolean;
  conversationsError: string;
  isLoadingMessages: boolean;
  messagesError: string;
  isSending: boolean;
  sendError: string;
  composerResetId: number;
  selectConversation: (conversationId: string) => void;
  startNewConversation: () => void;
  sendMessage: (content: string) => Promise<SendMessageResult>;
  retryLoadConversations: () => void;
  retryLoadMessages: () => void;
}

const ConversationContext = createContext<ConversationContextData | undefined>(
  undefined,
);

interface ConversationProviderProps {
  children: ReactNode;
}

export function ConversationProvider({ children }: ConversationProviderProps) {
  const [conversations, setConversations] = useState<ConversationListItem[]>([]);
  const [selectedConversationId, setSelectedConversationId] = useState<
    string | null
  >(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoadingConversations, setIsLoadingConversations] = useState(true);
  const [conversationsError, setConversationsError] = useState("");
  const [isLoadingMessages, setIsLoadingMessages] = useState(false);
  const [messagesError, setMessagesError] = useState("");
  const [isSending, setIsSending] = useState(false);
  const [sendError, setSendError] = useState("");
  const [composerResetId, setComposerResetId] = useState(0);

  const viewRef = useRef(0);
  const selectedIdRef = useRef<string | null>(null);
  const sendLockRef = useRef<number | null>(null);
  const isLoadingMessagesRef = useRef(false);
  const messagesErrorRef = useRef("");
  const listRequestRef = useRef(0);

  const loadConversations = useCallback(async () => {
    const requestId = ++listRequestRef.current;

    try {
      const data = await conversationService.list();

      if (listRequestRef.current !== requestId) return;

      setConversations(data);
      setConversationsError("");
    } catch {
      if (listRequestRef.current !== requestId) return;

      setConversationsError("Não foi possível carregar as conversas.");
    } finally {
      if (listRequestRef.current === requestId) {
        setIsLoadingConversations(false);
      }
    }
  }, []);

  useEffect(() => {
    const requestId = ++listRequestRef.current;

    void conversationService.list().then(
      (data) => {
        if (listRequestRef.current !== requestId) return;

        setConversations(data);
        setConversationsError("");
        setIsLoadingConversations(false);
      },
      () => {
        if (listRequestRef.current !== requestId) return;

        setConversationsError("Não foi possível carregar as conversas.");
        setIsLoadingConversations(false);
      },
    );

    return () => {
      if (listRequestRef.current === requestId) {
        listRequestRef.current += 1;
      }
    };
  }, []);

  const retryLoadConversations = useCallback(() => {
    setIsLoadingConversations(true);
    setConversationsError("");
    void loadConversations();
  }, [loadConversations]);

  const loadMessages = useCallback(async (conversationId: string) => {
    const viewId = ++viewRef.current;
    selectedIdRef.current = conversationId;
    isLoadingMessagesRef.current = true;
    messagesErrorRef.current = "";

    setSelectedConversationId(conversationId);
    setMessages([]);
    setMessagesError("");
    setSendError("");
    setIsLoadingMessages(true);
    setIsSending(false);

    try {
      const history = await conversationService.getMessages(conversationId);

      if (viewRef.current !== viewId) return;

      setMessages(history.messages);
    } catch {
      if (viewRef.current !== viewId) return;

      const errorMessage =
        "Não foi possível carregar as mensagens desta conversa.";
      messagesErrorRef.current = errorMessage;
      setMessagesError(errorMessage);
    } finally {
      if (viewRef.current === viewId) {
        isLoadingMessagesRef.current = false;
        setIsLoadingMessages(false);
      }
    }
  }, []);

  const selectConversation = useCallback(
    (conversationId: string) => {
      if (
        conversationId === selectedIdRef.current &&
        !messagesErrorRef.current &&
        !isLoadingMessagesRef.current
      ) {
        return;
      }

      setComposerResetId((current) => current + 1);
      void loadMessages(conversationId);
    },
    [loadMessages],
  );

  const startNewConversation = useCallback(() => {
    viewRef.current += 1;
    selectedIdRef.current = null;
    isLoadingMessagesRef.current = false;
    messagesErrorRef.current = "";

    setSelectedConversationId(null);
    setMessages([]);
    setMessagesError("");
    setSendError("");
    setIsLoadingMessages(false);
    setIsSending(false);
    setComposerResetId((current) => current + 1);
  }, []);

  const retryLoadMessages = useCallback(() => {
    const conversationId = selectedIdRef.current;

    if (!conversationId) return;

    void loadMessages(conversationId);
  }, [loadMessages]);

  const sendMessage = useCallback(
    async (content: string): Promise<SendMessageResult> => {
      const trimmed = content.trim();

      if (
        !trimmed ||
        sendLockRef.current === viewRef.current ||
        isLoadingMessagesRef.current
      ) {
        return { ok: false, restore: true };
      }

      const viewId = viewRef.current;
      sendLockRef.current = viewId;
      setIsSending(true);
      setSendError("");
      messagesErrorRef.current = "";
      setMessagesError("");

      setMessages((previous) => [
        ...previous,
        {
          id: crypto.randomUUID(),
          role: "user",
          content: trimmed,
          created_at: new Date().toISOString(),
        },
      ]);

      let createdNew = false;

      try {
        let conversationId = selectedIdRef.current;

        if (!conversationId) {
          const created = await conversationService.create();
          createdNew = true;
          conversationId = created.conversation_id;

          if (viewRef.current === viewId) {
            selectedIdRef.current = conversationId;
            setSelectedConversationId(conversationId);
          }
        }

        const response = await conversationService.sendMessage(
          conversationId,
          trimmed,
        );

        if (viewRef.current !== viewId) {
          if (createdNew) {
            void loadConversations();
          }

          return { ok: false, restore: false };
        }

        setMessages((previous) => [
          ...previous,
          {
            id: crypto.randomUUID(),
            role: "assistant",
            content: response.response.answer,
            created_at: new Date().toISOString(),
          },
        ]);

        if (createdNew) {
          void loadConversations();
        }

        return { ok: true };
      } catch {
        if (viewRef.current !== viewId) {
          if (createdNew) {
            void loadConversations();
          }

          return { ok: false, restore: false };
        }

        setMessages((previous) => previous.slice(0, -1));
        setSendError("Não foi possível enviar sua mensagem. Tente novamente.");

        if (createdNew) {
          void loadConversations();
        }

        return { ok: false, restore: true };
      } finally {
        if (sendLockRef.current === viewId) {
          sendLockRef.current = null;
        }

        if (viewRef.current === viewId) {
          setIsSending(false);
        }
      }
    },
    [loadConversations],
  );

  const value = useMemo(
    () => ({
      conversations,
      selectedConversationId,
      messages,
      isLoadingConversations,
      conversationsError,
      isLoadingMessages,
      messagesError,
      isSending,
      sendError,
      composerResetId,
      selectConversation,
      startNewConversation,
      sendMessage,
      retryLoadConversations,
      retryLoadMessages,
    }),
    [
      conversations,
      selectedConversationId,
      messages,
      isLoadingConversations,
      conversationsError,
      isLoadingMessages,
      messagesError,
      isSending,
      sendError,
      composerResetId,
      selectConversation,
      startNewConversation,
      sendMessage,
      retryLoadConversations,
      retryLoadMessages,
    ],
  );

  return (
    <ConversationContext.Provider value={value}>
      {children}
    </ConversationContext.Provider>
  );
}

export function useConversations(): ConversationContextData {
  const context = useContext(ConversationContext);

  if (!context) {
    throw new Error(
      "useConversations must be used within a ConversationProvider",
    );
  }

  return context;
}
