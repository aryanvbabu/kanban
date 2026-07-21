"use client";

import { useEffect, useMemo, useState, type FormEvent } from "react";
import { AiSidebar } from "@/components/AiSidebar";
import { KanbanBoard } from "@/components/KanbanBoard";
import { initialData, type BoardData } from "@/lib/kanban";

const STORAGE_KEY = "pm-authenticated";

type AuthState = "checking" | "signed-out" | "signed-in";
type BoardState = "idle" | "loading" | "ready" | "error";
type ChatMessage = {
  role: "user" | "assistant";
  content: string;
};

export default function Home() {
  const [authState, setAuthState] = useState<AuthState>("checking");
  const [formState, setFormState] = useState({ username: "", password: "" });
  const [error, setError] = useState<string | null>(null);
  const [boardState, setBoardState] = useState<BoardState>("idle");
  const [board, setBoard] = useState<BoardData | null>(null);
  const [saveError, setSaveError] = useState<string | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [aiError, setAiError] = useState<string | null>(null);
  const [aiLoading, setAiLoading] = useState(false);

  useEffect(() => {
    const existing = window.localStorage.getItem(STORAGE_KEY);
    setAuthState(existing === "true" ? "signed-in" : "signed-out");
  }, []);

  const handleSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const username = formState.username.trim();
    const password = formState.password.trim();

    if (username === "user" && password === "password") {
      window.localStorage.setItem(STORAGE_KEY, "true");
      setAuthState("signed-in");
      setFormState({ username: "", password: "" });
      setError(null);
      return;
    }

    setError("Invalid username or password.");
  };

  const handleLogout = () => {
    window.localStorage.removeItem(STORAGE_KEY);
    setAuthState("signed-out");
    setBoard(null);
    setBoardState("idle");
    setSaveError(null);
    setMessages([]);
    setAiError(null);
    setAiLoading(false);
  };

  const loadBoard = async () => {
    setBoardState("loading");
    setSaveError(null);
    try {
      const response = await fetch("/api/board", {
        headers: { "X-User": "user" },
      });
      if (!response.ok) {
        throw new Error("Unable to load board.");
      }
      const data = (await response.json()) as BoardData;
      setBoard(data);
      setBoardState("ready");
    } catch (loadError) {
      setBoardState("error");
      setSaveError(
        loadError instanceof Error ? loadError.message : "Unable to load board."
      );
    }
  };

  useEffect(() => {
    if (authState === "signed-in" && boardState === "idle") {
      void loadBoard();
    }
  }, [authState, boardState]);

  const handleBoardChange = async (nextBoard: BoardData) => {
    setBoard(nextBoard);
    setSaveError(null);
    try {
      const response = await fetch("/api/board", {
        method: "PUT",
        headers: {
          "Content-Type": "application/json",
          "X-User": "user",
        },
        body: JSON.stringify(nextBoard),
      });
      if (!response.ok) {
        throw new Error("Unable to save changes.");
      }
      const data = (await response.json()) as BoardData;
      setBoard(data);
    } catch (saveFailure) {
      setSaveError(
        saveFailure instanceof Error
          ? saveFailure.message
          : "Unable to save changes."
      );
    }
  };

  const handleAiSend = async (message: string) => {
    if (!board || aiLoading) {
      return;
    }
    setAiLoading(true);
    setAiError(null);
    setMessages((prev) => [...prev, { role: "user", content: message }]);

    try {
      const response = await fetch("/api/ai/board", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-User": "user",
        },
        body: JSON.stringify({
          message,
          history: messages.map((entry) => ({
            role: entry.role,
            content: entry.content,
          })),
        }),
      });
      if (!response.ok) {
        throw new Error("AI request failed.");
      }
      const payload = (await response.json()) as {
        message: string;
        board?: BoardData | null;
      };

      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: payload.message },
      ]);

      if (payload.board) {
        setBoard(payload.board);
      }
    } catch (error) {
      setAiError(
        error instanceof Error ? error.message : "AI request failed."
      );
    } finally {
      setAiLoading(false);
    }
  };

  const helperText = useMemo(
    () => error ?? "Sign in with the demo credentials to view your board.",
    [error]
  );

  if (authState === "checking") {
    return (
      <div className="flex min-h-screen items-center justify-center text-sm text-[var(--gray-text)]">
        Loading workspace...
      </div>
    );
  }

  if (authState === "signed-out") {
    return (
      <main className="flex min-h-screen items-center justify-center bg-[var(--surface)] px-6">
        <div className="w-full max-w-md rounded-[32px] border border-[var(--stroke)] bg-white p-8 shadow-[var(--shadow)]">
          <p className="text-xs font-semibold uppercase tracking-[0.35em] text-[var(--gray-text)]">
            Demo Access
          </p>
          <h1 className="mt-3 font-display text-3xl font-semibold text-[var(--navy-dark)]">
            Sign in to your board
          </h1>
          <p className="mt-3 text-sm leading-6 text-[var(--gray-text)]">
            {helperText}
          </p>
          <form onSubmit={handleSubmit} className="mt-6 space-y-4">
            <label className="block text-xs font-semibold uppercase tracking-[0.2em] text-[var(--gray-text)]">
              Username
              <input
                value={formState.username}
                onChange={(event) =>
                  setFormState((prev) => ({
                    ...prev,
                    username: event.target.value,
                  }))
                }
                placeholder="user"
                className="mt-2 w-full rounded-xl border border-[var(--stroke)] bg-white px-3 py-2 text-sm font-medium text-[var(--navy-dark)] outline-none transition focus:border-[var(--primary-blue)]"
                aria-label="Username"
                required
              />
            </label>
            <label className="block text-xs font-semibold uppercase tracking-[0.2em] text-[var(--gray-text)]">
              Password
              <input
                type="password"
                value={formState.password}
                onChange={(event) =>
                  setFormState((prev) => ({
                    ...prev,
                    password: event.target.value,
                  }))
                }
                placeholder="password"
                className="mt-2 w-full rounded-xl border border-[var(--stroke)] bg-white px-3 py-2 text-sm font-medium text-[var(--navy-dark)] outline-none transition focus:border-[var(--primary-blue)]"
                aria-label="Password"
                required
              />
            </label>
            <button
              type="submit"
              className="w-full rounded-full bg-[var(--secondary-purple)] px-4 py-3 text-xs font-semibold uppercase tracking-wide text-white transition hover:brightness-110"
            >
              Sign in
            </button>
          </form>
        </div>
      </main>
    );
  }

  if (boardState === "loading") {
    return (
      <div className="flex min-h-screen items-center justify-center text-sm text-[var(--gray-text)]">
        Loading board...
      </div>
    );
  }

  if (boardState === "error" || !board) {
    return (
      <main className="flex min-h-screen items-center justify-center bg-[var(--surface)] px-6">
        <div className="w-full max-w-md rounded-[32px] border border-[var(--stroke)] bg-white p-8 shadow-[var(--shadow)]">
          <h1 className="font-display text-2xl font-semibold text-[var(--navy-dark)]">
            Board unavailable
          </h1>
          <p className="mt-3 text-sm leading-6 text-[var(--gray-text)]">
            {saveError ?? "We could not load the board. Please try again."}
          </p>
          <button
            type="button"
            onClick={() => void loadBoard()}
            className="mt-6 rounded-full bg-[var(--secondary-purple)] px-4 py-2 text-xs font-semibold uppercase tracking-wide text-white transition hover:brightness-110"
          >
            Retry
          </button>
        </div>
      </main>
    );
  }

  return (
    <div className="relative">
      {saveError ? (
        <div className="absolute right-6 top-6 rounded-full border border-[var(--stroke)] bg-white px-4 py-2 text-xs font-semibold uppercase tracking-wide text-[var(--secondary-purple)] shadow-[var(--shadow)]">
          {saveError}
        </div>
      ) : null}
      <div className="mx-auto flex min-h-screen max-w-[1700px] flex-col gap-6 px-6 pb-16 pt-12 lg:flex-row">
        <div className="flex-1">
          <KanbanBoard
            initialBoard={board ?? initialData}
            onBoardChange={handleBoardChange}
            onLogout={handleLogout}
          />
        </div>
        <div className="lg:w-[360px]">
          <AiSidebar
            messages={messages}
            isLoading={aiLoading}
            error={aiError}
            onSend={handleAiSend}
          />
        </div>
      </div>
    </div>
  );
}
