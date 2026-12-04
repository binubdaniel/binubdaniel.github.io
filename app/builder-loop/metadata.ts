import { Metadata } from 'next';

export const metadata: Metadata = {
  metadataBase: new URL('https://binubabu.in'),
  title: "Builder Loop: measure and level up how you build with Claude",
  description:
    "Builder Loop is a Claude Code plugin that reads your local sessions, scores you on 8 attributes of an AI-native builder, then coaches you with prompt rewrites, CLAUDE.md rules and a 2-week plan. Runs on your machine; only an anonymised card is meant to be shared.",
  keywords: [
    "Builder Loop",
    "Claude Code plugin",
    "AI-native builder",
    "builder score",
    "prompt engineering coaching",
    "Claude Code skills",
    "developer self-reflection",
    "CLAUDE.md rules",
    "AI product building",
  ],
  openGraph: {
    title: "Builder Loop | Binu Babu",
    description:
      "Score how you build with Claude across 8 attributes, then turn the gaps into prompt rewrites, CLAUDE.md rules and a 2-week plan. Runs locally.",
    type: "website",
    url: "https://binubabu.in/builder-loop",
    images: [
      {
        url: "/homepage.webp",
        width: 1200,
        height: 630,
        alt: "Builder Loop, measure and level up how you build with Claude",
      },
    ],
  },
  twitter: {
    card: "summary_large_image",
    title: "Builder Loop | Binu Babu",
    description:
      "Score how you build with Claude across 8 attributes, then coach the gaps. Runs on your machine.",
    images: ["/homepage.webp"],
  },
};
