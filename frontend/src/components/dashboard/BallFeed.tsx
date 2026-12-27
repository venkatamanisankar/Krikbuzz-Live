import { useEffect, useRef, useState } from "react";
import { Activity, CircleDot, Zap } from "lucide-react";
import { getBalls, type Ball } from "../../services/balls";
import { usePredictionWindow } from "../../context/PredictionWindowContext";

const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8080";
const WS_URL = API_URL.replace(/^http/, "ws");

export default function BallFeed() {
  const [balls, setBalls] = useState<Ball[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [connected, setConnected] = useState(false);
  const lastSeq = useRef(0);
  const { handlePredictionEvent } = usePredictionWindow();

  useEffect(() => {
    let active = true;
    let socket: WebSocket | null = null;
    let reconnectTimer: number | undefined;

    const connect = (since: number) => {
      if (!active) return;

      socket = new WebSocket(
        `${WS_URL}/ws?matchId=demo&since=${since}`
      );

      socket.onopen = () => {
        if (active) {
          setConnected(true);
          setError("");
        }
      };

      socket.onmessage = (event) => {
        if (!active) return;

        try {
          const message = JSON.parse(event.data);

          if (message.type === "prediction_window") {
            handlePredictionEvent(message);
            return;
          }

          if (message.type !== "ball") return;

          handlePredictionEvent(message);

          const ball = message as Ball;

          if (typeof ball.seq !== "number" || ball.seq <= lastSeq.current) {
            return;
          }

          lastSeq.current = ball.seq;

          setBalls((previous) =>
            [ball, ...previous]
              .filter((item, index, array) =>
                array.findIndex((other) => other.seq === item.seq) === index
              )
              .slice(0, 20)
          );
        } catch {
          setError("Received an invalid delivery update.");
        }
      };

      socket.onclose = () => {
        if (!active) return;

        setConnected(false);
        reconnectTimer = window.setTimeout(() => {
          connect(lastSeq.current);
        }, 2000);
      };

      socket.onerror = () => {
        socket?.close();
      };
    };

    const startFeed = async () => {
      try {
        const history = await getBalls("demo", 0);

        if (!active) return;

        const ordered = [...history].sort((a, b) => a.seq - b.seq);

        if (ordered.length > 0) {
          lastSeq.current = ordered[ordered.length - 1].seq;

          setBalls(ordered.slice(-20).reverse());
        }

        setLoading(false);
        connect(lastSeq.current);
      } catch {
        if (!active) return;

        setError("Unable to load delivery history.");
        setLoading(false);
        connect(lastSeq.current);
      }
    };

    startFeed();

    return () => {
      active = false;
      window.clearTimeout(reconnectTimer);
      socket?.close();
    };
  }, []);

  const getDeliveryLabel = (ball: Ball) => {
    if (ball.is_wicket) return "WICKET";
    if (!ball.is_legal) return "EXTRA";
    if (ball.total_runs === 6) return "SIX";
    if (ball.total_runs === 4) return "FOUR";
    if (ball.total_runs === 0) return "DOT";
    return `${ball.total_runs} RUN${ball.total_runs === 1 ? "" : "S"}`;
  };

  const getDeliveryStyle = (ball: Ball) => {
    if (ball.is_wicket) return "border-red-400/30 bg-red-400/10 text-red-300";
    if (ball.total_runs === 6) return "border-green-400/30 bg-green-400/10 text-green-300";
    if (ball.total_runs === 4) return "border-blue-400/30 bg-blue-400/10 text-blue-300";
    return "border-white/10 bg-white/[0.03] text-slate-300";
  };

  return (
    <section className="rounded-2xl border border-white/10 bg-[#101d2e] p-5 shadow-xl">
      <div className="mb-5 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Activity size={19} className="text-green-400" />
          <h2 className="text-lg font-bold text-white">Ball-by-Ball Feed</h2>
        </div>

        <span className={`flex items-center gap-1 text-xs ${connected ? "text-green-400" : "text-yellow-400"}`}>
          <span className={`h-2 w-2 rounded-full ${connected ? "animate-pulse bg-green-400" : "bg-yellow-400"}`} />
          {connected ? "LIVE" : "CONNECTING"}
        </span>
      </div>

      {loading && (
        <p className="py-5 text-center text-sm text-slate-400">
          Loading deliveries...
        </p>
      )}

      {error && (
        <p className="mb-3 text-sm text-red-300">{error}</p>
      )}

      {!loading && balls.length === 0 && (
        <p className="py-5 text-center text-sm text-slate-400">
          Waiting for the next delivery...
        </p>
      )}

      <div className="space-y-3">
        {balls.map((ball) => (
          <article
            key={ball.seq}
            className="flex items-start gap-3 rounded-xl border border-white/5 bg-[#0b1727] p-3"
          >
            <div className={`flex h-11 min-w-11 items-center justify-center rounded-lg border text-xs font-black ${getDeliveryStyle(ball)}`}>
              {ball.is_wicket ? <Zap size={17} /> : ball.total_runs}
            </div>

            <div className="min-w-0 flex-1">
              <div className="flex flex-wrap items-center gap-2">
                <span className="text-xs font-bold text-slate-300">
                  Over {ball.over}.{ball.ball}
                </span>

                <span className={`rounded-full border px-2 py-0.5 text-[10px] font-bold ${getDeliveryStyle(ball)}`}>
                  {getDeliveryLabel(ball)}
                </span>

                {ball.is_wicket && ball.wicket_type && (
                  <span className="text-[10px] uppercase text-red-300">
                    {ball.wicket_type}
                  </span>
                )}
              </div>

              <p className="mt-1 text-sm leading-relaxed text-slate-400">
                {ball.commentary || "Delivery completed."}
              </p>
            </div>

            <CircleDot size={14} className="mt-1 shrink-0 text-slate-600" />
          </article>
        ))}
      </div>
    </section>
  );
}




