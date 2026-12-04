"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { markSubscribed } from "@/lib/newsletter-client";

type Status = "idle" | "loading" | "done" | "error";

interface CompactSubscribeProps {
  buttonLabel?: string;
  placeholder?: string;
  doneMessage?: string;
  /** Called after a successful subscribe (e.g. to auto-hide a bar). */
  onDone?: () => void;
}

// A minimal email + submit row that talks to /api/newsletter/subscribe and
// records the subscribe in localStorage so other prompts go quiet. Used by the
// mid-scroll essay bar and the Builder Loop download nudge.
export function CompactSubscribe({
  buttonLabel = "Subscribe",
  placeholder = "you@example.com",
  doneMessage,
  onDone,
}: CompactSubscribeProps) {
  const [email, setEmail] = useState("");
  const [status, setStatus] = useState<Status>("idle");
  const [message, setMessage] = useState("");

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    if (!email.trim()) return;
    setStatus("loading");
    setMessage("");
    try {
      const res = await fetch("/api/newsletter/subscribe", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error ?? "Something went wrong.");
      markSubscribed();
      setStatus("done");
      setMessage(doneMessage ?? data.message ?? "You are subscribed. Thanks.");
      onDone?.();
    } catch (err) {
      setStatus("error");
      setMessage(err instanceof Error ? err.message : "Something went wrong.");
    }
  }

  if (status === "done") {
    return <p className="text-sm font-light text-foreground">{message}</p>;
  }

  return (
    <div className="w-full">
      <form onSubmit={submit} className="flex w-full flex-col gap-2 sm:flex-row">
        <Input
          type="email"
          required
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          placeholder={placeholder}
          disabled={status === "loading"}
          aria-label="Email address"
        />
        <Button type="submit" disabled={status === "loading" || !email.trim()}>
          {status === "loading" ? "Subscribing…" : buttonLabel}
        </Button>
      </form>
      {status === "error" && (
        <p className="mt-2 text-sm text-red-600 dark:text-red-400">{message}</p>
      )}
    </div>
  );
}
