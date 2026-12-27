import { useEffect, useState } from "react";
import { getMatches, type Match } from "../../services/matches";
import PredictionPanel from "./PredictionPanel";
import { usePredictionWindow } from "../../context/PredictionWindowContext";

export default function MatchPredictionSection() {
  const { predictionWindow } = usePredictionWindow();
  const [match, setMatch] = useState<Match | null>(null);

  useEffect(() => {
    let active = true;

    const loadMatch = async () => {
      try {
        const matches = await getMatches();
        if (active) {
          setMatch(matches.find((item) => item.id === "demo") ?? null);
        }
      } catch (error) {
        console.error("Unable to load match for predictions:", error);
      }
    };

    loadMatch();
    const interval = window.setInterval(loadMatch, 3000);

    return () => {
      active = false;
      window.clearInterval(interval);
    };
  }, []);

  if (!match) {
    return (
      <div className="rounded-2xl border border-white/10 bg-[#101d2e] p-5 text-sm text-slate-400">
        Loading prediction details...
      </div>
    );
  }

  const currentScore = match.innings_scores.find(
    (score) => score.innings === match.current_innings
  );

  if (!currentScore) return null;

  const nextOver = Math.floor(currentScore.legal_balls / 6);

  return (
    <PredictionPanel
      innings={match.current_innings}
      over={nextOver}
      predictionWindow={predictionWindow}
    />
  );
}

