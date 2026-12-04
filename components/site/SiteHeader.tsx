import Link from "next/link";
import { ThemeSwitcher } from "@/components/theme-switcher";

// Canonical site-wide top nav. Used on every marketing page (home, blog,
// playbook). Essays & Notes is highlighted because it is the freshest, most
// frequently updated surface; the booking CTA lives in the hero and footers.
export function SiteHeader() {
  return (
    <header className="sticky top-0 z-40 border-b border-border bg-background/80 backdrop-blur">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">
        <Link
          href="/"
          aria-label="Binu Babu, home"
          className="transition-opacity hover:opacity-80"
        >
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src="/favicon-96x96.png" alt="Binu Babu" className="h-8 w-8 rounded-md" />
        </Link>
        <nav className="flex items-center gap-5 text-sm font-light text-muted-foreground sm:gap-6">
          <Link
            href="/blog"
            className="inline-flex items-center whitespace-nowrap border border-border px-3 py-1.5 text-foreground transition-colors hover:border-foreground hover:bg-foreground hover:text-background"
          >
            Essays &amp; Notes
          </Link>
          <Link
            href="/product-playbook"
            className="hidden transition-colors hover:text-foreground sm:inline"
          >
            Playbook
          </Link>
          <Link
            href="/builder-loop"
            className="hidden transition-colors hover:text-foreground sm:inline"
          >
            Builder Loop
          </Link>
          <ThemeSwitcher />
        </nav>
      </div>
    </header>
  );
}
