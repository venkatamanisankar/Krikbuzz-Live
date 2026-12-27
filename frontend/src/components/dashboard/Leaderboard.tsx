
import { useEffect, useState } from "react";
import { Trophy, Medal, RefreshCw, Target, CheckCircle2 } from "lucide-react";
import {
  getLeaderboard,
  type LeaderboardEntry,
} from "../../services/leaderboard";

export default function Leaderboard() {
  const [entries, setEntries] = useState<LeaderboardEntry[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;

    const loadLeaderboard = async () => {
      try {
        const response = await getLeaderboard();

        if (active) {
          setEntries(response.leaderboard);
          setError("");
        }
      } catch {
        if (active) {
          setError("Unable to load leaderboard.");
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    };

    loadLeaderboard();

    const interval = window.setInterval(loadLeaderboard, 5000);

    return () => {
      active = false;
      window.clearInterval(interval);
    };
  }, []);

  return (
    <section className="rounded-2xl border border-white/10 bg-[#101e30] p-5">
      <div className="mb-5 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <Trophy className="text-yellow-400" size={22} />

          <div>
            <h2 className="text-lg font-bold text-white">
              Leaderboard
            </h2>
            <p className="text-xs text-slate-400">
              Top match predictors
            </p>
          </div>
        </div>

        <RefreshCw className="text-slate-400" size={17} />
      </div>

      {loading ? (
        <p className="text-sm text-slate-400">
          Loading leaderboard...
        </p>
      ) : error ? (
        <p className="text-sm text-red-400">{error}</p>
      ) : entries.length === 0 ? (
        <p className="text-sm text-slate-400">
          No predictions yet.
        </p>
      ) : (
        <div className="space-y-3">
          {entries.map((entry) => (
            <div
              key={entry.user_id}
              className="rounded-xl border border-white/5 bg-[#17273b] p-4"
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <div className="flex h-9 w-9 items-center justify-center rounded-full bg-white/5">
                    {entry.rank === 1 ? (
                      <Trophy
                        size={17}
                        className="text-yellow-400"
                      />
                    ) : entry.rank === 2 || entry.rank === 3 ? (
                      <Medal
                        size={17}
                        className="text-slate-300"
                      />
                    ) : (
                      <span className="text-sm font-bold text-slate-300">
                        {entry.rank}
                      </span>
                    )}
                  </div>

                  <div>
                    <p className="font-semibold text-white">
                      {entry.username}
                    </p>
                    <p className="text-xs text-slate-400">
                      Rank #{entry.rank}
                    </p>
                  </div>
                </div>

                <div className="text-right">
                  <p className="text-lg font-bold text-green-400">
                    {entry.points} pts
                  </p>
                  <p className="text-[10px] text-slate-400">
                    Total points
                  </p>
                </div>
              </div>

              <div className="mt-4 grid grid-cols-3 gap-2 border-t border-white/5 pt-3">
                <div className="rounded-lg bg-[#0b1727] p-2 text-center">
                  <Target
                    size={15}
                    className="mx-auto mb-1 text-blue-400"
                  />
                  <p className="text-sm font-bold text-white">
                    {entry.total_predictions}
                  </p>
                  <p className="text-[10px] text-slate-400">
                    Predictions
                  </p>
                </div>

                <div className="rounded-lg bg-[#0b1727] p-2 text-center">
                  <CheckCircle2
                    size={15}
                    className="mx-auto mb-1 text-green-400"
                  />
                  <p className="text-sm font-bold text-white">
                    {entry.exact_predictions}
                  </p>
                  <p className="text-[10px] text-slate-400">
                    Exact
                  </p>
                </div>

                <div className="rounded-lg bg-[#0b1727] p-2 text-center">
                  <Medal
                    size={15}
                    className="mx-auto mb-1 text-yellow-400"
                  />
                  <p className="text-sm font-bold text-white">
                    {entry.adjacent_predictions}
                  </p>
                  <p className="text-[10px] text-slate-400">
                    Adjacent
                  </p>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}
