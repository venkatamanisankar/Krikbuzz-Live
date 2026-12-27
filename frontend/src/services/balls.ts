
import api from "./api";

export interface Ball {
  seq: number;
  match_cycle: number;
  innings: number;
  over: number;
  ball: number;
  batsman_runs: number;
  extras: number;
  total_runs: number;
  is_legal: boolean;
  is_wicket: boolean;
  wicket_type: string | null;
  commentary: string | null;
}

export const getBalls = async (
  matchId: string,
  since: number = 0
): Promise<Ball[]> => {
  const response = await api.get<Ball[]>(
    `/api/matches/${matchId}/balls`,
    {
      params: {
        since,
        limit: 20
      }
    }
  );

  return response.data;
};
