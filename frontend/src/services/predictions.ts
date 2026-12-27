import api from "./api";

export type PredictionBucket = "0-5" | "6-10" | "11+";

export interface PredictionData {
  innings: number;
  over: number;
  bucket: PredictionBucket;
}

export interface PredictionResponse {
  message: string;
  prediction: {
    id: number;
    match_cycle: number;
    innings: number;
    over: number;
    bucket: PredictionBucket;
    points: number;
  };
}

export const submitPrediction = async (
  data: PredictionData
): Promise<PredictionResponse> => {
  const response = await api.post<PredictionResponse>(
    "/api/predictions/",
    data
  );

  return response.data;
};
