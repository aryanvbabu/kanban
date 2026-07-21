import { useMemo, useState, type FormEvent } from "react";

type ChatMessage = {
  role: "user" | "assistant";
  content: string;
};

type AiSidebarProps = {
  messages: ChatMessage[];
  isLoading: boolean;
  error: string | null;
  onSend: (message: string) => Promise<void>;
};

export const AiSidebar = ({ messages, isLoading, error, onSend }: AiSidebarProps) => {
  const [draft, setDraft] = useState("");

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const trimmed = draft.trim();
    if (!trimmed || isLoading) {
      return;
    }
    setDraft("");
    await onSend(trimmed);
  };

  const helperText = useMemo(() => {
    if (error) {
      return error;
    }
    if (isLoading) {
      return "Thinking...";
    }
    return "Ask the AI to create, edit, or move cards.";
  }, [error, isLoading]);

  return (
    <aside className="flex h-full w-full flex-col rounded-[28px] border border-[var(--stroke)] bg-white/80 p-5 shadow-[var(--shadow)] backdrop-blur">
      <div className="flex items-center justify-between gap-3">
        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.35em] text-[var(--gray-text)]">
            Assistant
          </p>
          <h2 className="mt-2 font-display text-xl font-semibold text-[var(--navy-dark)]">
            Kanban AI
          </h2>
        </div>
        <span className="rounded-full border border-[var(--stroke)] px-3 py-1 text-xs font-semibold uppercase tracking-wide text-[var(--primary-blue)]">
          Beta
        </span>
      </div>

      <div className="mt-5 flex-1 space-y-3 overflow-y-auto pr-2">
        {messages.length === 0 ? (
          <div className="rounded-2xl border border-dashed border-[var(--stroke)] px-4 py-6 text-xs font-semibold uppercase tracking-[0.2em] text-[var(--gray-text)]">
            Start a new conversation.
          </div>
        ) : null}
        {messages.map((message, index) => (
          <div
            key={`${message.role}-${index}`}
            className={
              message.role === "user"
                ? "ml-auto max-w-[85%] rounded-2xl bg-[var(--primary-blue)] px-4 py-3 text-sm text-white shadow-[0_10px_18px_rgba(32,157,215,0.25)]"
                : "mr-auto max-w-[85%] rounded-2xl border border-[var(--stroke)] bg-white px-4 py-3 text-sm text-[var(--navy-dark)]"
            }
          >
            {message.content}
          </div>
        ))}
      </div>

      <p className="mt-4 text-xs font-semibold uppercase tracking-[0.2em] text-[var(--gray-text)]">
        {helperText}
      </p>

      <form onSubmit={handleSubmit} className="mt-3 flex gap-2">
        <input
          value={draft}
          onChange={(event) => setDraft(event.target.value)}
          placeholder="Ask about the board..."
          className="flex-1 rounded-full border border-[var(--stroke)] bg-white px-4 py-2 text-sm text-[var(--navy-dark)] outline-none transition focus:border-[var(--primary-blue)]"
          aria-label="AI prompt"
        />
        <button
          type="submit"
          disabled={isLoading}
          className="rounded-full bg-[var(--secondary-purple)] px-4 py-2 text-xs font-semibold uppercase tracking-wide text-white transition hover:brightness-110 disabled:cursor-not-allowed disabled:opacity-70"
        >
          Send
        </button>
      </form>
    </aside>
  );
};
