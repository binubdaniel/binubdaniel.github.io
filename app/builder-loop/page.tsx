import {
  ArrowRight,
  Download,
  Gauge,
  Compass,
  RefreshCw,
  ShieldCheck,
  Terminal,
  CheckCircle2,
} from "lucide-react";
import { Eyebrow } from "@/components/ui/eyebrow";
import { SiteFooter } from "@/components/site/SiteFooter";
import { CompactSubscribe } from "@/components/newsletter/CompactSubscribe";

const ZIP = "/builder-loop/builder-loop-plugin.zip";

const attributes = [
  { id: "A1", name: "Problem framing & intent", desc: "Stating what done looks like and what is out of scope before the work starts." },
  { id: "A2", name: "Context engineering", desc: "Durable memory, decision logs and project skills so each session starts warm." },
  { id: "A3", name: "Orchestration & decomposition", desc: "Planning, delegating to subagents, and breaking work into the right pieces." },
  { id: "A4", name: "Verification & quality taste", desc: "Running the checks, reading the diff, and knowing when something is actually done." },
  { id: "A5", name: "Judgement & healthy scepticism", desc: "Asking for trade-offs and pushing back instead of taking the first answer." },
  { id: "A6", name: "Outcome orientation / shipping", desc: "Turning sessions into commits, decisions and deliverables, not loose threads." },
  { id: "A7", name: "User & business centricity", desc: "Framing the work around real owners, customers and the number it should move." },
  { id: "A8", name: "Leverage & systematising", desc: "Turning repeated prompts into skills, rules and tooling that compound." },
];

const commands = [
  { cmd: "/builder-loop:builder-reflect", what: "Scores on 8 attributes, a private report, and an anonymised share card.", when: "Every 4 to 6 weeks" },
  { cmd: "/builder-loop:builder-reflect session", what: "The same reflection, scoped to just the current session.", when: "After a big piece of work" },
  { cmd: "/builder-loop:builder-advisor", what: "Top improvements with prompt templates, CLAUDE.md rules, skill drafts and a 2-week plan.", when: "Any time" },
  { cmd: "/builder-loop:builder-advisor session", what: "Live coaching on the work in progress, before you continue.", when: "Mid-task" },
];

export default function BuilderLoop() {
  return (
    <div className="min-h-screen bg-background text-foreground">
      <div className="max-w-6xl mx-auto px-6 py-20">
        {/* Hero */}
        <div className="mb-16 max-w-3xl">
          <Eyebrow>Builder Loop</Eyebrow>
          <h1 className="mt-6 text-5xl font-thin tracking-tight text-foreground md:text-6xl">
            How good are you at building with Claude?
          </h1>
          <p className="mt-6 text-lg font-light leading-relaxed text-muted-foreground">
            Most AI tools automate the work. Builder Loop makes the person
            better at directing it. It reads your own Claude Code sessions,
            scores you across eight attributes of an AI-native builder, then
            turns the gaps into concrete changes, and checks next time whether
            the habits stuck. Measure, improve, re-measure.
          </p>
          <div className="mt-8 flex flex-wrap gap-4">
            <a
              href={ZIP}
              download
              className="inline-flex items-center gap-3 bg-foreground px-7 py-3.5 font-light text-background transition-all duration-300 hover:bg-foreground/80"
            >
              <Download className="h-4 w-4" />
              <span>Download the plugin</span>
            </a>
            <a
              href="#install"
              className="inline-flex items-center gap-3 border border-border px-7 py-3.5 font-light text-foreground transition-colors hover:border-foreground"
            >
              <span>How to install</span>
              <ArrowRight className="h-4 w-4" />
            </a>
          </div>
        </div>

        {/* The loop */}
        <div className="mb-12 border border-border p-8">
          <h2 className="text-xl font-light text-foreground">The loop</h2>
          <p className="mt-3 max-w-3xl text-sm font-light leading-relaxed text-muted-foreground">
            Two Claude Code commands that run entirely on your machine. One
            measures, one coaches, and the loop closes when you reflect again and
            see what moved.
          </p>

          <div className="mt-8 grid gap-6 md:grid-cols-3">
            <div className="border border-border p-6">
              <Gauge className="h-6 w-6 text-foreground" />
              <p className="mt-4 text-xs uppercase tracking-[0.2em] text-muted-foreground">
                Reflect
              </p>
              <h3 className="mt-2 font-light text-foreground">Get your score</h3>
              <p className="mt-2 text-sm font-light leading-relaxed text-muted-foreground">
                A score on eight attributes, a radar of your shape, and the real
                sessions behind each one, in a tabbed report that opens in any
                browser. Honest, not flattering.
              </p>
            </div>
            <div className="border border-border p-6">
              <Compass className="h-6 w-6 text-foreground" />
              <p className="mt-4 text-xs uppercase tracking-[0.2em] text-muted-foreground">
                Advise
              </p>
              <h3 className="mt-2 font-light text-foreground">Fix the gaps</h3>
              <p className="mt-2 text-sm font-light leading-relaxed text-muted-foreground">
                Before and after rewrites of your own prompts, CLAUDE.md rules,
                skill drafts, and a two-week plan you can actually follow, in the
                same tabbed page you open in your browser.
              </p>
            </div>
            <div className="border border-border p-6">
              <RefreshCw className="h-6 w-6 text-foreground" />
              <p className="mt-4 text-xs uppercase tracking-[0.2em] text-muted-foreground">
                Re-measure
              </p>
              <h3 className="mt-2 font-light text-foreground">See what stuck</h3>
              <p className="mt-2 text-sm font-light leading-relaxed text-muted-foreground">
                Each run checks which earlier habits you adopted, so progress is
                tracked over time, not guessed at.
              </p>
            </div>
          </div>
        </div>

        {/* Privacy */}
        <div className="mb-12 border border-border p-8">
          <div className="flex items-start gap-4">
            <ShieldCheck className="mt-1 h-6 w-6 flex-shrink-0 text-foreground" />
            <div>
              <h2 className="text-lg font-light text-foreground">
                It runs on your machine
              </h2>
              <p className="mt-3 max-w-3xl text-sm font-light leading-relaxed text-muted-foreground">
                Builder Loop reads your Claude Code transcripts locally and
                writes everything to a folder in your home directory. Nothing is
                uploaded. The private report quotes your own prompts and stays on
                your disk. The only thing meant to leave is an anonymised share
                card, scores and habits with no prompt text. It is an HTML page
                that opens in any browser, with a markdown copy to paste, so you
                can send it to a lead or compare across a team without exposing
                your work.
              </p>
            </div>
          </div>
        </div>

        {/* What it scores */}
        <div className="mb-12 border border-border p-8">
          <h2 className="text-xl font-light text-foreground">What it scores</h2>
          <p className="mt-3 max-w-3xl text-sm font-light leading-relaxed text-muted-foreground">
            Eight attributes of an AI-native product builder. The scoring reads
            your behaviour, not your volume. More sessions is not a better score.
          </p>
          <div className="mt-8 grid gap-4 md:grid-cols-2">
            {attributes.map((a) => (
              <div
                key={a.id}
                className="flex gap-4 border border-border p-4 transition-all hover:border-foreground"
              >
                <CheckCircle2 className="mt-0.5 h-5 w-5 flex-shrink-0 text-foreground" />
                <div>
                  <h3 className="font-light text-foreground">
                    <span className="text-muted-foreground">{a.id}</span>{" "}
                    {a.name}
                  </h3>
                  <p className="mt-1 text-sm font-light leading-relaxed text-muted-foreground">
                    {a.desc}
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Commands */}
        <div className="mb-12 border border-border p-8">
          <h2 className="text-xl font-light text-foreground">The commands</h2>
          <div className="mt-6 divide-y divide-border border border-border">
            {commands.map((c) => (
              <div
                key={c.cmd}
                className="grid gap-2 p-5 md:grid-cols-[minmax(0,1.1fr)_minmax(0,1.6fr)_minmax(0,0.9fr)] md:items-start md:gap-6"
              >
                <code className="text-sm font-light text-foreground">
                  {c.cmd}
                </code>
                <p className="text-sm font-light leading-relaxed text-muted-foreground">
                  {c.what}
                </p>
                <p className="text-xs uppercase tracking-[0.15em] text-muted-foreground md:text-right">
                  {c.when}
                </p>
              </div>
            ))}
          </div>
        </div>

        {/* Install */}
        <div id="install" className="mb-12 scroll-mt-6 border border-border p-8">
          <div className="flex items-start gap-4">
            <Terminal className="mt-1 h-6 w-6 flex-shrink-0 text-foreground" />
            <div className="w-full">
              <h2 className="text-lg font-light text-foreground">Install</h2>
              <ol className="mt-4 space-y-3 text-sm font-light leading-relaxed text-muted-foreground">
                <li>
                  <span className="text-foreground">1.</span> Download{" "}
                  <a href={ZIP} download className="text-foreground underline underline-offset-4 hover:no-underline">
                    builder-loop-plugin.zip
                  </a>
                  .
                </li>
                <li>
                  <span className="text-foreground">2.</span> In Claude, open
                  Customize, then Plugins, then Upload, and choose the zip. To
                  roll it out to a team, add it to your org&rsquo;s plugin
                  catalog instead.
                </li>
                <li>
                  <span className="text-foreground">3.</span> Run{" "}
                  <code className="text-foreground">/builder-loop:builder-reflect</code>{" "}
                  for your first score, then{" "}
                  <code className="text-foreground">/builder-loop:builder-advisor</code>{" "}
                  to turn it into a plan.
                </li>
              </ol>
              <a
                href={ZIP}
                download
                className="mt-6 inline-flex items-center gap-3 bg-foreground px-7 py-3.5 font-light text-background transition-all duration-300 hover:bg-foreground/80"
              >
                <Download className="h-4 w-4" />
                <span>Download the plugin</span>
              </a>
            </div>
          </div>
        </div>

        {/* Optional essays nudge (never gates the download) */}
        <div className="mb-12 border border-border p-8">
          <p className="text-xs uppercase tracking-[0.2em] text-muted-foreground">
            Optional
          </p>
          <h2 className="mt-3 text-xl font-light text-foreground">
            Prefer essays to plugins?
          </h2>
          <p className="mt-2 max-w-xl text-sm font-light leading-relaxed text-muted-foreground">
            I write occasionally about building AI products you can hand real
            work to. No spam, and the download above never needs your email.
          </p>
          <div className="mt-6 max-w-md">
            <CompactSubscribe buttonLabel="Send me essays" />
          </div>
        </div>

        {/* Close */}
        <div className="flex flex-col items-start justify-between gap-6 border border-border p-8 md:flex-row md:items-center">
          <div>
            <h2 className="text-xl font-light text-foreground">
              Building with Claude across a team?
            </h2>
            <p className="mt-2 max-w-xl font-light leading-relaxed text-muted-foreground">
              Builder Loop gives everyone the same honest signal and a plan to
              act on it. If you want a second set of eyes on how your team builds
              with AI, let us talk it through.
            </p>
          </div>
          <a
            href="https://calendar.app.google/8aUmjsXDvFni8wF38"
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex flex-shrink-0 items-center gap-3 bg-foreground px-8 py-4 font-light text-background transition-all duration-300 hover:bg-foreground/80"
          >
            <span>Book a strategy call</span>
            <ArrowRight className="h-4 w-4" />
          </a>
        </div>
      </div>

      <SiteFooter />
    </div>
  );
}
