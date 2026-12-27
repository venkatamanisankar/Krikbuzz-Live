
import api from "./api";

export interface LeaderboardEntry {
  rank: number;
  user_id: number;
  username: string;
  points: number;
  total_predictions: number;
  exact_predictions: number;
  adjacent_predictions: number;
}

export interface LeaderboardResponse {
  match_id: string;
  leaderboard: LeaderboardEntry[];
}

export const getLeaderboard = async (): Promise<LeaderboardResponse> => {
  const response = await api.get<LeaderboardResponse>("/api/leaderboard/");
  return response.data;
};
