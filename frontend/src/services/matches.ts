import api from "./api";

export interface InningsScore {
  innings: number;
  runs: number;
  wickets: number;
  overs: string;
  legal_balls: number;
  run_rate: number;
}

export interface Match {
  id: string;
  name: string;
  status: string;
  team1: string;
  team2: string;
  venue: string;
  match_cycle: number;
  current_innings: number;
  innings_scores: InningsScore[];
}

export const getMatches = async (): Promise<Match[]> => {
  const response = await api.get<Match[]>("/api/matches");
  return response.data;
};
