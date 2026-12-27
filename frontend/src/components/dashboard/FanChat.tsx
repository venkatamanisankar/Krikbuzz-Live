import { useEffect, useState } from "react";
import { MessageCircle, Send } from "lucide-react";
import {
  getChatMessages,
  sendChatMessage,
  type ChatMessage,
} from "../../services/chat";

export default function FanChat() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;

    const loadMessages = async () => {
      try {
        const data = await getChatMessages();
        if (active) setMessages(data);
      } catch {
        if (active) setError("Unable to load chat messages.");
      }
    };

    loadMessages();
    const interval = window.setInterval(loadMessages, 3000);

    return () => {
      active = false;
      window.clearInterval(interval);
    };
  }, []);

  const handleSend = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();

    const text = message.trim();
    if (!text || loading) return;

    setLoading(true);
    setError("");

    try {
      const sentMessage = await sendChatMessage(text);
      setMessages((previous) => {
        if (previous.some((item) => item.id === sentMessage.id)) return previous;
        return [...previous, sentMessage];
      });
      setMessage("");
    } catch (err: unknown) {
      const responseError = err as {
        response?: { data?: { detail?: string } };
      };
      setError(
        responseError.response?.data?.detail ||
          "Message could not be sent. Please try again."
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="rounded-2xl border border-white/10 bg-[#101e30] p-5">
      <div className="mb-5 flex items-center gap-3">
        <MessageCircle className="text-green-400" size={22} />
        <div>
          <h2 className="text-lg font-bold text-white">Fan Chat</h2>
          <p className="text-xs text-slate-400">Chat with other cricket fans</p>
        </div>
      </div>

      <div className="mb-4 max-h-80 space-y-3 overflow-y-auto rounded-xl bg-[#0b1727] p-4">
        {messages.length === 0 ? (
          <p className="text-center text-sm text-slate-400">
            No messages yet. Start the conversation!
          </p>
        ) : (
          messages.map((item) => (
            <div key={item.id} className="rounded-lg bg-[#17273b] p-3">
              <div className="mb-1 flex items-center justify-between gap-2">
                <span className="text-sm font-semibold text-green-400">
                  {item.username}
                </span>
                <span className="text-xs text-slate-500">
                  {new Date(item.created_at).toLocaleTimeString([], {
                    hour: "2-digit",
                    minute: "2-digit",
                  })}
                </span>
              </div>
              <p className="break-words text-sm text-slate-200">{item.text}</p>
            </div>
          ))
        )}
      </div>

      <form onSubmit={handleSend} className="flex gap-2">
        <input
          value={message}
          onChange={(event) => setMessage(event.target.value)}
          placeholder="Share your match thoughts..."
          maxLength={500}
          className="min-w-0 flex-1 rounded-xl border border-white/10 bg-[#0b1727] px-4 py-3 text-sm text-white outline-none placeholder:text-slate-500 focus:border-green-500"
        />
        <button
          type="submit"
          disabled={loading || !message.trim()}
          className="flex items-center gap-2 rounded-xl bg-green-600 px-4 py-3 text-sm font-semibold text-white transition hover:bg-green-500 disabled:cursor-not-allowed disabled:opacity-50"
        >
          <Send size={16} />
          <span className="hidden sm:inline">
            {loading ? "Sending..." : "Send"}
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
