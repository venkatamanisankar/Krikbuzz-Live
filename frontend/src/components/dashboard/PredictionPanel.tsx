import { useEffect, useState } from "react";
import { CheckCircle2, Target, Trophy } from "lucide-react";
import {
  submitPrediction,
  type PredictionBucket,
} from "../../services/predictions";

interface PredictionPanelProps {
  innings: number;
  over: number;
  predictionWindow: {
    match_cycle: number;
    innings: number;
    over: number;
    seconds_remaining: number;
    is_open: boolean;
  } | null;
}

const buckets: PredictionBucket[] = ["0-5", "6-10", "11+"];

export default function PredictionPanel({
  innings,
  over,
  predictionWindow,
}: PredictionPanelProps) {
  const [selected, setSelected] = useState<PredictionBucket | null>(null);
  const [submitted, setSubmitted] = useState(false);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    setSelected(null);
    setSubmitted(false);
    setMessage("");
    setError("");
  }, [innings, over]);

  const isWindowOpen =
    predictionWindow?.is_open === true &&
    predictionWindow.innings === innings &&
    predictionWindow.over === over;

  const handleSubmit = async () => {
    if (!selected || loading || submitted) return;

    setLoading(true);
    setError("");
    setMessage("");

    try {
      const response = await submitPrediction({
        innings,
        over,
        bucket: selected,
      });

      setSubmitted(true);
      setMessage(response.message);
    } catch (err: any) {
      setError(
        err.response?.data?.detail ||
          "Unable to submit prediction. Please try again."
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="rounded-2xl border border-white/10 bg-[#101d2e] p-5 shadow-xl">
      <div className="flex items-center gap-2">
        <Target className="text-yellow-400" size={21} />
        <h2 className="text-lg font-bold text-white">Over Prediction</h2>
      </div>

      <p className="mt-2 text-sm text-slate-400">
        Predict the total runs in the next over.
      </p>

      <div className="mt-4 rounded-xl border border-white/10 bg-[#0b1727] p-3">
        <p className="text-xs text-slate-400">Predicting for</p>
        <p className="mt-1 font-bold text-white">
          Innings {innings} · Over {over + 1}
        </p>
      </div>

      <div className={`mt-3 rounded-lg p-3 text-center text-sm font-semibold ${
        isWindowOpen
          ? "border border-green-400/30 bg-green-400/10 text-green-300"
          : "border border-yellow-400/20 bg-yellow-400/10 text-yellow-300"
      }`}>
        {isWindowOpen
          ? `Prediction window open · ${predictionWindow.seconds_remaining}s remaining`
          : "Prediction window closed · Wait for the next over"}
      </div>

      <div className="mt-4 grid grid-cols-3 gap-2">
        {buckets.map((bucket) => (
          <button
            key={bucket}
            type="button"
            disabled={submitted || loading || !isWindowOpen}
            onClick={() => {
              setSelected(bucket);
              setError("");
            }}
            className={`rounded-xl border px-2 py-4 text-center text-sm font-bold transition ${
              selected === bucket
                ? "border-green-400 bg-green-400/15 text-green-300"
                : "border-white/10 bg-[#0b1727] text-slate-300 hover:border-green-400/40"
            } disabled:cursor-not-allowed disabled:opacity-60`}
          >
            {bucket}
            <span className="mt-1 block text-[10px] font-normal text-slate-400">
              runs
            </span>
          </button>
        ))}
      </div>

      <button
        type="button"
        onClick={handleSubmit}
        disabled={!selected || loading || submitted || !isWindowOpen}
        className="mt-4 flex w-full items-center justify-center gap-2 rounded-xl bg-green-500 px-4 py-3 font-bold text-[#07111f] transition hover:bg-green-400 disabled:cursor-not-allowed disabled:opacity-40"
      >
        {loading ? (
          "Submitting..."
        ) : submitted ? (
          <>
            <CheckCircle2 size={18} />
            Prediction Submitted
          </>
        ) : (
          <>
            <Trophy size={18} />
            Submit Prediction
          </>
        )}
      </button>

      {message && (
        <p className="mt-3 text-center text-sm text-green-300">{message}</p>
      )}

      {error && (
        <p className="mt-3 text-center text-sm text-red-300">{error}</p>
      )}
    </section>
  );
}




