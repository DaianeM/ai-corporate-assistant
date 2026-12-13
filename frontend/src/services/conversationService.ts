
import { api } from "./api";
import type {
  ConversationCreatedResponse,
  ConversationListItem,
  ChatResponse,
  MessageHistoryResponse,
} from "../types/api";

export const conversationService = {
  async create(): Promise<ConversationCreatedResponse> {
    const { data } = await api.post<ConversationCreatedResponse>(
      "/conversations"
    );

    return data;
  },

  async sendMessage(
    conversationId: string,
    message: string
  ): Promise<ChatResponse> {
    const { data } = await api.post<ChatResponse>(
      `/conversations/${conversationId}/messages`,
      { message }
    );

    return data;
  },

  async list(): Promise<ConversationListItem[]> {
    const { data } = await api.get<ConversationListItem[]>("/conversations");

    return data;
  },

  async getMessages(
    conversationId: string
  ): Promise<MessageHistoryResponse> {
    const { data } = await api.get<MessageHistoryResponse>(
      `/conversations/${conversationId}/messages`
    );

    return data;
  },
};
