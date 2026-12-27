import { useEffect, useState } from "react";
import { Activity, MapPin, Radio } from "lucide-react";
import { getMatches, type Match } from "../../services/matches";

export default function LiveScoreboard() {
  const [match, setMatch] = useState<Match | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;

    const loadMatch = async () => {
      try {
        const matches = await getMatches();
        if (active) {
          setMatch(matches.find((item) => item.id === "demo") ?? null);
          setError("");
        }
      } catch {
        if (active) setError("Unable to load live match. Please try again.");
      } finally {
        if (active) setLoading(false);
      }
    };

    loadMatch();
    const interval = window.setInterval(loadMatch, 3000);

    return () => {
      active = false;
      window.clearInterval(interval);
    };
  }, []);

  if (loading) {
    return (
      <div className="rounded-2xl border border-white/10 bg-[#101d2e] p-8 text-center text-slate-400">
        Loading live scoreboard...
      </div>
    );
  }

  if (error || !match) {
    return (
      <div className="rounded-2xl border border-red-400/20 bg-[#101d2e] p-6 text-center text-red-300">
        {error || "Demo match not found."}
      </div>
    );
  }

  const currentScore = match.innings_scores.find(
    (score) => score.innings === match.current_innings
  );

  return (
    <section className="overflow-hidden rounded-2xl border border-white/10 bg-[#101d2e] shadow-xl">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-white/10 px-5 py-4">
        <div>
          <p className="text-sm font-semibold text-slate-300">{match.name}</p>
          <div className="mt-2 flex items-center gap-2 text-xs text-slate-400">
            <MapPin size={14} />
            {match.venue}
          </div>
        </div>

        <span className="flex items-center gap-2 rounded-full bg-green-400/10 px-3 py-1.5 text-xs font-bold uppercase tracking-wider text-green-400">
          <Radio size={14} className="animate-pulse" />
          {match.status}
        </span>
      </div>

      <div className="grid grid-cols-2 gap-4 p-5 sm:p-7">
        {[match.team1, match.team2].map((team, index) => {
          const innings = match.innings_scores.find(
            (score) => score.innings === index + 1
          );

          return (
            <div
              key={team}
              className={`rounded-xl border p-4 sm:p-5 ${
                match.current_innings === index + 1
                  ? "border-green-400/40 bg-green-400/5"
                  : "border-white/10 bg-white/[0.02]"
              }`}
            >
              <p className="text-sm font-semibold text-slate-300">{team}</p>
              <p className="mt-3 text-3xl font-black tracking-tight text-white sm:text-4xl">
                {innings ? `${innings.runs}/${innings.wickets}` : "0/0"}
              </p>
              <p className="mt-2 text-xs text-slate-400">
                Overs: {innings?.overs ?? "0.0"}
              </p>
            </div>
          );
        })}
      </div>

      <div className="grid grid-cols-2 gap-3 border-t border-white/10 bg-black/10 p-5">
        <div>
          <p className="text-xs text-slate-400">Current innings</p>
          <p className="mt-1 font-bold text-white">
            {match.current_innings}
          </p>
        </div>
        <div>
          <p className="flex items-center gap-1 text-xs text-slate-400">
            <Activity size={13} /> Run rate
          </p>
          <p className="mt-1 font-bold text-green-400">
            {currentScore?.run_rate.toFixed(2) ?? "0.00"}
          </p>
        </div>
      </div>
    </section>
  );
}
