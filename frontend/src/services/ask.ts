import api from "./api";

export interface AskMatchResponse {
  question: string;
  answer: string;
}

export const askMatch = async (
  question: string
): Promise<AskMatchResponse> => {
  const response = await api.post<AskMatchResponse>("/api/ask/", {
    question,
  });
  return response.data;
};
