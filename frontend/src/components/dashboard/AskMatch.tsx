import { useState } from "react";
import { Bot, Send, User } from "lucide-react";
import { askMatch } from "../../services/ask";

interface Conversation {
  id: number;
  question: string;
  answer: string;
}

export default function AskMatch() {
  const [question, setQuestion] = useState("");
  const [conversation, setConversation] = useState<Conversation[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleAsk = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();

    const text = question.trim();
    if (!text || loading) return;

    setLoading(true);
    setError("");

    try {
      const response = await askMatch(text);

      setConversation((previous) => [
        ...previous,
        {
          id: Date.now(),
          question: text,
          answer: response.answer,
        },
      ]);

      setQuestion("");
    } catch (err: unknown) {
      const responseError = err as {
        response?: { data?: { detail?: string } };
      };

      setError(
        responseError.response?.data?.detail ||
          "Unable to get an answer. Please try again."
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="rounded-2xl border border-white/10 bg-[#101e30] p-5">
      <div className="mb-5 flex items-center gap-3">
        <Bot className="text-green-400" size={23} />
        <div>
          <h2 className="text-lg font-bold text-white">Ask the Match</h2>
          <p className="text-xs text-slate-400">
            Ask AI about the current match
          </p>
        </div>
      </div>

      <div className="mb-4 max-h-80 space-y-4 overflow-y-auto">
        {conversation.length === 0 ? (
          <div className="rounded-xl bg-[#0b1727] p-5 text-center">
            <Bot className="mx-auto mb-2 text-green-400" size={30} />
            <p className="text-sm text-slate-300">
              What would you like to know about the match?
            </p>
            <p className="mt-2 text-xs text-slate-500">
              Example: What is the current score?
            </p>
          </div>
        ) : (
          conversation.map((item) => (
            <div key={item.id} className="space-y-3">
              <div className="ml-auto max-w-[90%] rounded-xl bg-green-600/15 p-3">
                <div className="mb-1 flex items-center gap-2 text-xs font-semibold text-green-400">
                  <User size={14} />
                  You
                </div>
                <p className="text-sm text-slate-200">{item.question}</p>
              </div>

              <div className="max-w-[90%] rounded-xl bg-[#0b1727] p-3">
                <div className="mb-1 flex items-center gap-2 text-xs font-semibold text-green-400">
                  <Bot size={14} />
                  Krikbuzz AI
                </div>
                <p className="text-sm leading-relaxed text-slate-200">
                  {item.answer}
                </p>
              </div>
            </div>
          ))
        )}
      </div>

      <form onSubmit={handleAsk} className="flex gap-2">
        <input
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          placeholder="Ask about the match..."
          maxLength={300}
          className="min-w-0 flex-1 rounded-xl border border-white/10 bg-[#0b1727] px-4 py-3 text-sm text-white outline-none placeholder:text-slate-500 focus:border-green-500"
        />

        <button
          type="submit"
          disabled={loading || !question.trim()}
          className="flex items-center justify-center gap-2 rounded-xl bg-green-600 px-4 py-3 text-sm font-semibold text-white transition hover:bg-green-500 disabled:cursor-not-allowed disabled:opacity-50"
        >
          <Send size={16} />
          <span className="hidden sm:inline">
            {loading ? "Thinking..." : "Ask"}
          </span>
        </button>
      </form>

      {error && (
        <p role="alert" className="mt-3 text-sm text-red-400">
          {error}
        </p>
      )}
    </section>
  );
}
