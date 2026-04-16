"use client";

import { useState, useRef, useEffect } from "react";
import { Button, Stack } from "@/ui-kit";
import api from "@/lib/api";

interface Message {
  role: "user" | "assistant";
  content: string;
}

export default function ChatbotWidget() {
  const [open, setOpen] = useState(false);
  const [messages, setMessages] = useState<Message[]>([
    { role: "assistant", content: "Hi! I'm your B2B Deal Negotiator assistant. I can help you navigate the platform, explain features, or guide you through creating requirements, proposals, and contracts. What would you like to know?" },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const endRef = useRef<HTMLDivElement>(null);
  const tutorialTriggered = useRef(false);

  // Auto-open with tutorial on first visit
  useEffect(() => {
    if (tutorialTriggered.current) return;
    const hasSeenTutorial = localStorage.getItem("chatbot_tutorial_seen");
    if (!hasSeenTutorial) {
      tutorialTriggered.current = true;
      const timer = setTimeout(async () => {
        setOpen(true);
        setLoading(true);
        try {
          const { data } = await api.post("/chatbot", {
            message: "I just logged in for the first time. Give me a quick guided tour of the platform — what can I do here and how do I get started? Keep it short and friendly with step-by-step instructions.",
            history: [],
          });
          setMessages([{ role: "assistant", content: data.reply }]);
        } catch {
          setMessages([{
            role: "assistant",
            content: "Welcome to B2B Deal Negotiator! Here's a quick tour:\n\n1. **Dashboard** — See your deals, stats, and explore services\n2. **New Requirement** — Describe what you need, AI extracts the details\n3. **Matches** — See ranked vendor services that fit\n4. **Proposals** — Negotiate terms with counter-proposals\n5. **Contracts** — Sign deals digitally\n\nTry creating your first requirement to get started!",
          }]);
        } finally {
          setLoading(false);
          localStorage.setItem("chatbot_tutorial_seen", "true");
        }
      }, 2000);
      return () => clearTimeout(timer);
    }
  }, []);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  async function send() {
    if (!input.trim() || loading) return;
    const userMsg: Message = { role: "user", content: input };
    const newMessages = [...messages, userMsg];
    setMessages(newMessages);
    setInput("");
    setLoading(true);

    try {
      const { data } = await api.post("/chatbot", {
        message: input,
        history: newMessages.slice(-10),
      });
      setMessages([...newMessages, { role: "assistant", content: data.reply }]);
    } catch {
      setMessages([...newMessages, { role: "assistant", content: "Sorry, I couldn't process that. Please try again." }]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <>
      {/* FAB button */}
      <button
        onClick={() => setOpen(!open)}
        className="fixed bottom-6 right-6 z-[100] w-14 h-14 rounded-full bg-[var(--color-primary)] text-[var(--color-button-text)] shadow-[var(--shadow-lg)] flex items-center justify-center hover:scale-110 transition-transform cursor-pointer"
        style={{ boxShadow: "0 0 20px color-mix(in srgb, var(--color-primary) 40%, transparent)" }}
        aria-label="Open chat assistant"
      >
        {open ? (
          <svg className="w-6 h-6" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
          </svg>
        ) : (
          <svg className="w-6 h-6" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <path strokeLinecap="round" strokeLinejoin="round" d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
          </svg>
        )}
      </button>

      {/* Chat panel */}
      {open && (
        <div className="fixed bottom-24 right-6 z-[100] w-[380px] max-h-[520px] glass-strong rounded-[var(--radius-lg)] shadow-[var(--shadow-lg)] flex flex-col overflow-hidden"
          style={{ animation: "slideUp 0.3s ease-out" }}
        >
          {/* Header */}
          <div className="px-4 py-3 border-b border-[var(--color-border)] flex items-center gap-3">
            <div className="w-8 h-8 rounded-full bg-[var(--color-primary)] flex items-center justify-center text-[var(--color-button-text)] text-sm font-bold">
              AI
            </div>
            <div>
              <p className="body-sm font-medium text-[var(--color-text)]">Platform Assistant</p>
              <p className="caption">Ask me anything about the platform</p>
            </div>
          </div>

          {/* Messages */}
          <div className="flex-1 overflow-y-auto p-4 space-y-3 min-h-[300px]">
            {messages.map((msg, i) => (
              <div key={i} className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}>
                <div
                  className={`max-w-[85%] px-3 py-2 rounded-[var(--radius-md)] body-sm ${
                    msg.role === "user"
                      ? "bg-[var(--color-primary)] text-[var(--color-button-text)]"
                      : "bg-[var(--color-surface-muted)] text-[var(--color-text)]"
                  }`}
                >
                  <p className="whitespace-pre-wrap">{msg.content}</p>
                </div>
              </div>
            ))}
            {loading && (
              <div className="flex justify-start">
                <div className="bg-[var(--color-surface-muted)] px-4 py-2 rounded-[var(--radius-md)]">
                  <span className="flex gap-1">
                    <span className="w-2 h-2 bg-[var(--color-text-muted)] rounded-full animate-bounce" style={{ animationDelay: "0ms" }} />
                    <span className="w-2 h-2 bg-[var(--color-text-muted)] rounded-full animate-bounce" style={{ animationDelay: "150ms" }} />
                    <span className="w-2 h-2 bg-[var(--color-text-muted)] rounded-full animate-bounce" style={{ animationDelay: "300ms" }} />
                  </span>
                </div>
              </div>
            )}
            <div ref={endRef} />
          </div>

          {/* Input */}
          <div className="p-3 border-t border-[var(--color-border)]">
            <form
              onSubmit={(e) => { e.preventDefault(); send(); }}
              className="flex gap-2"
            >
              <input
                value={input}
                onChange={(e) => setInput(e.target.value)}
                placeholder="Ask about the platform..."
                className="flex-1 px-3 py-2 bg-[var(--color-surface)] border border-[var(--color-border)] rounded-[var(--radius-sm)] body-sm text-[var(--color-text)] placeholder:text-[var(--color-text-muted)] focus:outline-none focus:border-[var(--color-primary)]"
              />
              <Button type="submit" size="sm" disabled={!input.trim() || loading}>
                Send
              </Button>
            </form>
          </div>
        </div>
      )}
    </>
  );
}
