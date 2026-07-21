import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { vi } from "vitest";
import Home from "@/app/page";

const mockBoard = {
  columns: [
    { id: "col-backlog", title: "Backlog", cardIds: ["card-1"] },
    { id: "col-done", title: "Done", cardIds: [] },
  ],
  cards: {
    "card-1": {
      id: "card-1",
      title: "Test card",
      details: "Mocked details",
    },
  },
};

const mockFetch = () => {
  return vi.fn().mockResolvedValue({
    ok: true,
    json: async () => mockBoard,
  } as Response);
};

const signIn = async () => {
  await userEvent.type(screen.getByLabelText(/username/i), "user");
  await userEvent.type(screen.getByLabelText(/password/i), "password");
  await userEvent.click(screen.getByRole("button", { name: /sign in/i }));
};

describe("Home auth gate", () => {
  beforeEach(() => {
    window.localStorage.clear();
    vi.stubGlobal("fetch", mockFetch());
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("shows the sign-in form when signed out", async () => {
    render(<Home />);
    expect(
      await screen.findByRole("heading", { name: /sign in to your board/i })
    ).toBeInTheDocument();
  });

  it("allows signing in with demo credentials", async () => {
    render(<Home />);
    await screen.findByLabelText(/username/i);
    await signIn();
    expect(
      await screen.findByRole("heading", { name: /kanban studio/i })
    ).toBeInTheDocument();
  });

  it("allows signing out after login", async () => {
    render(<Home />);
    await screen.findByLabelText(/username/i);
    await signIn();
    await userEvent.click(screen.getByRole("button", { name: /log out/i }));
    expect(
      await screen.findByRole("heading", { name: /sign in to your board/i })
    ).toBeInTheDocument();
  });
});
