// Client-side memory of whether a reader has subscribed to or dismissed a
// newsletter prompt. Readers are anonymous (no login), so localStorage is the
// pragmatic signal we use to avoid nagging people who already said yes or no.
// Every access is guarded: private mode, disabled storage and quota errors all
// degrade to "false" rather than throwing.

const SUBSCRIBED = "nl:subscribed";
const DISMISSED = "nl:dismissed";

function get(key: string): boolean {
  if (typeof window === "undefined") return false;
  try {
    return window.localStorage.getItem(key) === "1";
  } catch {
    return false;
  }
}

function set(key: string) {
  if (typeof window === "undefined") return;
  try {
    window.localStorage.setItem(key, "1");
  } catch {
    /* ignore: private mode, quota, or storage disabled */
  }
}

/** True once the reader has subscribed anywhere on the site. */
export function isSubscribed(): boolean {
  return get(SUBSCRIBED);
}

/** True once the reader has dismissed the mid-scroll subscribe prompt. */
export function isPromptDismissed(): boolean {
  return get(DISMISSED);
}

/** Record a successful subscribe, so every prompt goes quiet afterwards. */
export function markSubscribed() {
  set(SUBSCRIBED);
}

/** Record that the reader dismissed the mid-scroll prompt. */
export function markPromptDismissed() {
  set(DISMISSED);
}
