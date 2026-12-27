import api from "./api";

export interface ChatMessage {
  id: number;
  username: string;
  text: string;
  created_at: string;
}

export const getChatMessages = async (): Promise<ChatMessage[]> => {
  const response = await api.get<ChatMessage[]>("/api/chat/");
  return response.data;
};

export const sendChatMessage = async (text: string): Promise<ChatMessage> => {
  const response = await api.post<ChatMessage>("/api/chat/", { text });
  return response.data;
};
