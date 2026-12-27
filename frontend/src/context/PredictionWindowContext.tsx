import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useState,
  type ReactNode,
} from "react";

interface PredictionWindow {
  match_cycle: number;
  innings: number;
  over: number;
  seconds_remaining: number;
  is_open: boolean;
}

interface PredictionWindowContextType {
  predictionWindow: PredictionWindow | null;
  handlePredictionEvent: (message: any) => void;
}

const PredictionWindowContext =
  createContext<PredictionWindowContextType | undefined>(undefined);

export function PredictionWindowProvider({
  children,
}: {
  children: ReactNode;
}) {
  const [predictionWindow, setPredictionWindow] =
    useState<PredictionWindow | null>(null);

  const handlePredictionEvent = useCallback((message: any) => {
    if (message.type === "prediction_window") {
      setPredictionWindow({
        match_cycle: message.match_cycle,
        innings: message.innings,
        over: message.over,
        seconds_remaining: message.seconds,
        is_open: true,
      });
    }

    if (
      message.type === "ball" ||
      message.type === "innings_started" ||
      message.type === "new_match_started" ||
      message.type === "match_completed"
    ) {
      setPredictionWindow((previous) =>
        previous ? { ...previous, is_open: false, seconds_remaining: 0 } : null
      );
    }
  }, []);

  useEffect(() => {
    const interval = window.setInterval(() => {
      setPredictionWindow((previous) => {
        if (!previous || !previous.is_open) return previous;

        const remaining = Math.max(0, previous.seconds_remaining - 1);

        return {
          ...previous,
          seconds_remaining: remaining,
          is_open: remaining > 0,
        };
      });
    }, 1000);

    return () => window.clearInterval(interval);
  }, []);

  return (
    <PredictionWindowContext.Provider
      value={{ predictionWindow, handlePredictionEvent }}
    >
      {children}
    </PredictionWindowContext.Provider>
  );
}

export function usePredictionWindow() {
  const context = useContext(PredictionWindowContext);

  if (!context) {
    throw new Error(
      "usePredictionWindow must be used inside PredictionWindowProvider"
    );
  }

  return context;
}
