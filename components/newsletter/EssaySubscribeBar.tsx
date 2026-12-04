"use client";

import { useEffect, useState } from "react";
import { X } from "lucide-react";
import { CompactSubscribe } from "@/components/newsletter/CompactSubscribe";
import {
  isSubscribed,
  isPromptDismissed,
  markPromptDismissed,
} from "@/lib/newsletter-client";

// A slim, dismissible subscribe bar that appears once a reader is partway
// through an essay. Deliberately inline at the bottom (not a blocking overlay)
// so it never covers the article and never trips the mobile intrusive-
// interstitial penalty. Shown once per visitor, and never if they have already
// subscribed or dismissed it. It also steps aside near the very bottom, where
// the article's own end-of-post subscribe section takes over.
export function EssaySubscribeBar() {
  const [visible, setVisible] = useState(false);

  useEffect(() => {
    if (isSubscribed() || isPromptDismissed()) return;

    let active = true;
    const onScroll = () => {
      if (!active) return;
      const total = document.documentElement.scrollHeight;
      const ratio = total > 0 ? (window.scrollY + window.innerHeight) / total : 0;
      // Show in the middle stretch of the article; stand down near the end so
      // it does not double up with the inline end-of-post CTA.
      setVisible(ratio >= 0.45 && ratio < 0.9);
    };
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
    return () => {
      active = false;
      window.removeEventListener("scroll", onScroll);
    };
  }, []);

  function dismiss() {
    markPromptDismissed();
    setVisible(false);
  }

  if (!visible) return null;

  return (
    <div
      className="fixed inset-x-0 bottom-0 z-40 border-t border-border bg-background/95 backdrop-blur"
      style={{ paddingBottom: "env(safe-area-inset-bottom)" }}
      role="region"
      aria-label="Subscribe to new essays"
    >
      <div className="mx-auto flex max-w-6xl flex-col gap-3 px-6 py-4 sm:flex-row sm:items-center sm:justify-between sm:gap-8">
        <div className="min-w-0">
          <p className="text-sm font-light text-foreground">
            Enjoying this? Get new essays by email.
          </p>
          <p className="text-xs font-light text-muted-foreground">
            No spam, just the occasional note when I publish.
          </p>
        </div>
        <div className="flex items-center gap-3 sm:w-auto sm:max-w-sm sm:flex-1">
          <div className="min-w-0 flex-1">
            <CompactSubscribe
              buttonLabel="Subscribe"
              doneMessage="You are on the list. Thanks."
              onDone={() => setTimeout(() => setVisible(false), 1800)}
            />
          </div>
          <button
            type="button"
            onClick={dismiss}
            aria-label="Dismiss"
            className="flex-shrink-0 text-muted-foreground transition-colors hover:text-foreground"
          >
            <X className="h-4 w-4" />
          </button>
        </div>
      </div>
    </div>
  );
}
