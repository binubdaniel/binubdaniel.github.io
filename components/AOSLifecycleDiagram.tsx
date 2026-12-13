import React from "react";

/**
 * AOS delivery lifecycle, drawn as a quiet line diagram.
 * Goals feed Systems and Capabilities, which feed Routines, which produce
 * Outcomes. Outcomes loop back to reshape the next cycle. Continuous
 * evaluation, governance, observability and feedback wrap the whole lifecycle.
 *
 * Styling follows the site: thin strokes, generous whitespace, theme tokens for
 * every neutral (fill-foreground / fill-muted-foreground / stroke-border) so it
 * tracks light and dark. The five layer accents are muted, desaturated hues,
 * kept legible on white and on black without the primary-colour loudness.
 */

const LAYER = {
  goals: "#5f80b3",
  systems: "#5e9a82",
  capabilities: "#bd6f6a",
  routines: "#b8964f",
};

interface AOSLifecycleDiagramProps {
  showHeading?: boolean;
  className?: string;
}

const AOSLifecycleDiagram: React.FC<AOSLifecycleDiagramProps> = ({
  showHeading = true,
  className = "",
}) => {
  return (
    <figure className={`m-0 ${className}`}>
      {showHeading && (
        <figcaption className="mb-10 max-w-2xl">
          <h3 className="text-2xl font-thin tracking-tight text-foreground md:text-3xl">
            From intent to impact, in five layers
          </h3>
          <p className="mt-3 text-sm font-light leading-relaxed text-muted-foreground">
            Define the goal, ground it in systems and capabilities, operationalise
            it as routines, and measure the outcome, then let what you learn
            reshape the next goal. Every layer is a decision before it is a build.
          </p>
        </figcaption>
      )}

      <svg
        viewBox="0 0 640 480"
        role="img"
        aria-label="Goals feed Systems and Capabilities, which feed Routines, which produce Outcomes. Outcomes loop back to reshape the next cycle. Continuous evaluation, governance, observability and feedback wrap the whole lifecycle."
        className="mx-auto block h-auto w-full max-w-[560px]"
        style={{ fontFamily: "inherit" }}
      >
        {/* governance ring + captions, muted */}
        <g className="fill-muted-foreground stroke-border">
          <rect
            x="10"
            y="10"
            width="620"
            height="460"
            rx="30"
            fill="none"
            strokeWidth="1.5"
            strokeDasharray="4 8"
          />
          <text
            x="320"
            y="458"
            textAnchor="middle"
            fontSize="12.5"
            className="fill-muted-foreground"
            stroke="none"
          >
            Continuous evaluation · Governance · Observability · Feedback
          </text>
          <text
            x="606"
            y="242"
            transform="rotate(90 606 242)"
            textAnchor="middle"
            fontSize="11.5"
            className="fill-muted-foreground"
            stroke="none"
          >
            outcomes feed back
          </text>
        </g>

        {/* layer lines: amber Routines -> Outcomes first, under the diamond */}
        <g fill="none" strokeWidth="4" strokeLinejoin="round" strokeLinecap="round">
          <path d="M300 330 V405" stroke={LAYER.routines} />
          <path d="M300 80 V120 L185 205 V245 L300 330" stroke={LAYER.systems} />
          <path d="M300 80 V120 L415 205 V245 L300 330" stroke={LAYER.capabilities} />
          <path d="M300 80 V112" stroke={LAYER.goals} />
        </g>

        {/* feedback loop: leaves Outcomes, up the right side, back into Goals */}
        <g className="stroke-foreground" fill="none" strokeLinecap="round" strokeLinejoin="round">
          <path d="M320 405 H585 V80 H310" strokeWidth="3" strokeDasharray="1 10" />
          <path d="M322 73 L308 80 L322 87" strokeWidth="3" />
        </g>

        {/* stations */}
        <g strokeWidth="3.5" className="fill-background">
          <circle cx="300" cy="80" r="13" stroke={LAYER.goals} />
          <circle cx="185" cy="225" r="13" stroke={LAYER.systems} />
          <circle cx="415" cy="225" r="13" stroke={LAYER.capabilities} />
          <circle cx="300" cy="330" r="13" stroke={LAYER.routines} />
          <circle cx="300" cy="405" r="15" className="fill-foreground stroke-foreground" />
        </g>

        {/* labels */}
        <g className="fill-foreground" style={{ fontFamily: "inherit" }}>
          <text x="272" y="74" textAnchor="end" fontSize="16" fontWeight="500">Goals</text>
          <text x="163" y="219" textAnchor="end" fontSize="16" fontWeight="500">Systems</text>
          <text x="437" y="219" fontSize="16" fontWeight="500">Capabilities</text>
          <text x="322" y="324" fontSize="16" fontWeight="500">Routines</text>
          <text x="272" y="399" textAnchor="end" fontSize="16" fontWeight="500">Outcomes</text>
        </g>
        <g className="fill-muted-foreground" style={{ fontFamily: "inherit" }}>
          <text x="272" y="91" textAnchor="end" fontSize="12">Intent and problem</text>
          <text x="163" y="236" textAnchor="end" fontSize="12">Environment</text>
          <text x="437" y="236" fontSize="12">Intelligence</text>
          <text x="322" y="341" fontSize="12">Execution patterns</text>
          <text x="272" y="416" textAnchor="end" fontSize="12">Value and impact</text>
        </g>
      </svg>
    </figure>
  );
};

export default AOSLifecycleDiagram;
