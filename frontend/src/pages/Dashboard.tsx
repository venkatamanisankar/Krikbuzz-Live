import { useAuth } from "../context/AuthContext";
import LiveScoreboard from "../components/dashboard/LiveScoreboard";
import BallFeed from "../components/dashboard/BallFeed";
import MatchPredictionSection from "../components/dashboard/MatchPredictionSection";
import Leaderboard from "../components/dashboard/Leaderboard";
import FanChat from "../components/dashboard/FanChat";
import AskMatch from "../components/dashboard/AskMatch";
import { Activity, LogOut } from "lucide-react";

function Dashboard() {
  const { user, logout } = useAuth();

  return (
    <main className="min-h-screen bg-[#07111f] text-white">
      <header className="border-b border-white/10 bg-[#0b1727]">
        <div className="mx-auto flex max-w-6xl items-center justify-between gap-4 px-4 py-4 sm:px-6">
          <div>
            <h1 className="text-2xl font-black tracking-tight">
              Krikbuzz <span className="text-green-400">Live</span>
            </h1>
            <p className="mt-1 text-xs text-slate-400">
              Your real-time cricket match centre
            </p>
          </div>

          <div className="flex items-center gap-3">
            <span className="hidden text-sm text-slate-300 sm:block">
              {user?.username}
            </span>
            <button
              onClick={logout}
              className="flex items-center gap-2 rounded-lg border border-white/10 px-3 py-2 text-sm text-slate-300 transition hover:bg-white/10"
            >
              <LogOut size={16} />
              Logout
            </button>
          </div>
        </div>
      </header>

      <div className="mx-auto max-w-6xl space-y-6 px-4 py-7 sm:px-6">
        <section>
          <div className="mb-4 flex items-center gap-2">
            <Activity className="text-green-400" size={20} />
            <h2 className="text-lg font-bold">Live Match Centre</h2>
          </div>
          <LiveScoreboard />
        </section>

        <section className="grid gap-6 lg:grid-cols-[1.5fr_1fr]">
          <BallFeed />
          <MatchPredictionSection />
        </section>

        <Leaderboard />

        <FanChat />

        <AskMatch />
      </div>
    </main>
  );
}

export default Dashboard;
