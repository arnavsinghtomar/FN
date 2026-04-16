"use client";

import { useEffect, useState, useRef, useCallback } from "react";
import api from "@/lib/api";

interface Notification {
  id: string;
  type: string;
  title: string;
  message: string;
  link: string | null;
  is_read: boolean;
  created_at: string;
}

export default function NotificationBell() {
  const [open, setOpen] = useState(false);
  const [notifications, setNotifications] = useState<Notification[]>([]);
  const [unreadCount, setUnreadCount] = useState(0);
  const [toast, setToast] = useState<Notification | null>(null);
  const seenToasts = useRef(new Set<string>());
  const ref = useRef<HTMLDivElement>(null);

  const load = useCallback(async () => {
    try {
      const { data } = await api.get("/notifications");
      setNotifications(data.items || []);
      setUnreadCount(data.unread_count || 0);

      // Show toast only for NEW unread (not previously seen)
      const newest = (data.items || []).find(
        (n: Notification) => !n.is_read && !seenToasts.current.has(n.id)
      );
      if (newest) {
        seenToasts.current.add(newest.id);
        setToast(newest);
        setTimeout(() => setToast(null), 5000);
      }
    } catch {
      // silently fail — user may not be logged in yet
    }
  }, []);

  useEffect(() => {
    load();
    const interval = setInterval(load, 30000);
    return () => clearInterval(interval);
  }, [load]);

  // Click outside to close
  useEffect(() => {
    function handleClick(e: MouseEvent) {
      if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false);
    }
    document.addEventListener("mousedown", handleClick);
    return () => document.removeEventListener("mousedown", handleClick);
  }, []);

  async function markRead(id: string) {
    try {
      await api.patch(`/notifications/${id}/read`);
      setNotifications((prev) =>
        prev.map((n) => (n.id === id ? { ...n, is_read: true } : n))
      );
      setUnreadCount((c) => Math.max(0, c - 1));
    } catch {}
  }

  async function markAllRead() {
    try {
      await api.patch("/notifications/read-all");
      setNotifications((prev) => prev.map((n) => ({ ...n, is_read: true })));
      setUnreadCount(0);
    } catch {}
  }

  return (
    <>
      {/* Toast popup */}
      {toast && (
        <div className="fixed top-4 right-4 z-[200] max-w-sm" style={{ animation: "slideUp 0.3s ease-out" }}>
          <div className="glass-strong rounded-[var(--radius-md)] p-4 shadow-[var(--shadow-lg)] cursor-pointer hover:scale-[1.02] transition-transform"
            onClick={() => setToast(null)}
          >
            <div className="flex items-start gap-3">
              <div className="w-8 h-8 rounded-full bg-[color-mix(in_srgb,var(--color-primary)_20%,transparent)] flex items-center justify-center text-[var(--color-primary)] body-sm font-bold shrink-0">
                !
              </div>
              <div className="flex-1 min-w-0">
                <p className="body-sm font-medium text-[var(--color-text)]">{toast.title}</p>
                <p className="caption mt-0.5">{toast.message}</p>
              </div>
              <button onClick={(e) => { e.stopPropagation(); setToast(null); }} className="caption text-[var(--color-text-muted)] hover:text-[var(--color-text)] cursor-pointer">
                &times;
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Bell */}
      <div ref={ref} className="relative">
        <button
          onClick={() => setOpen(!open)}
          className="relative p-2 rounded-[var(--radius-sm)] hover:bg-[var(--color-surface-muted)] transition-colors cursor-pointer"
          aria-label="Notifications"
        >
          <svg className="w-5 h-5 text-[var(--color-text)]" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8">
            <path strokeLinecap="round" strokeLinejoin="round" d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9" />
          </svg>
          {unreadCount > 0 && (
            <span className="absolute -top-0.5 -right-0.5 w-5 h-5 bg-[var(--color-primary)] text-[var(--color-button-text)] rounded-full flex items-center justify-center text-[10px] font-bold">
              {unreadCount > 9 ? "9+" : unreadCount}
            </span>
          )}
        </button>

        {open && (
          <div className="absolute right-0 top-full mt-2 w-80 glass-strong rounded-[var(--radius-md)] shadow-[var(--shadow-lg)] z-50 overflow-hidden">
            <div className="flex items-center justify-between px-4 py-3 border-b border-[var(--color-border)]">
              <span className="body-sm font-medium text-[var(--color-text)]">Notifications</span>
              {unreadCount > 0 && (
                <button onClick={markAllRead} className="caption text-[var(--color-primary)] hover:underline cursor-pointer">Mark all read</button>
              )}
            </div>
            <div className="max-h-80 overflow-y-auto">
              {notifications.length === 0 ? (
                <p className="caption text-center py-8">No notifications</p>
              ) : (
                <div className="p-1 space-y-1">
                  {notifications.map((n) => (
                    <button
                      key={n.id}
                      onClick={() => markRead(n.id)}
                      className={`w-full text-left px-3 py-2.5 rounded-[var(--radius-sm)] transition-colors cursor-pointer ${
                        n.is_read ? "hover:bg-[var(--color-surface-muted)]" : "bg-[color-mix(in_srgb,var(--color-primary)_6%,transparent)]"
                      }`}
                    >
                      <div className="flex items-start gap-2">
                        <span className="text-[var(--color-primary)] mt-0.5">{n.is_read ? "○" : "●"}</span>
                        <div className="flex-1 min-w-0">
                          <p className="body-sm font-medium text-[var(--color-text)] truncate">{n.title}</p>
                          <p className="caption">{n.message}</p>
                          <p className="caption mt-1 text-[var(--color-text-muted)]">{new Date(n.created_at).toLocaleDateString()}</p>
                        </div>
                      </div>
                    </button>
                  ))}
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </>
  );
}
