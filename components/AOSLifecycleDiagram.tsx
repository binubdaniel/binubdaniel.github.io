import React from "react";

/**
 * AOS delivery lifecycle, drawn as a metro-style line diagram.
 * Goals feed Systems and Capabilities, which feed Routines, which produce
 * Outcomes. Outcomes loop back to reshape the earlier layers. Continuous
 * evaluation, governance, observability and feedback wrap the whole lifecycle.
 *
 * Neutrals use the site's theme tokens (fill-foreground / fill-muted-foreground
 * / stroke-border) so the diagram follows light and dark mode. The five layer
 * accents are fixed mid-tone hues chosen to stay legible on white and on black.
 */

const LAYER = {
  goals: "#3b82f6",
  systems: "#10b981",
  capabilities: "#ef4444",
  routines: "#f59e0b",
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
        <figcaption className="mb-8 max-w-2xl">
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
        viewBox="0 0 560 470"
        role="img"
        aria-label="Goals feed Systems and Capabilities, which feed Routines, which produce Outcomes. Outcomes loop back to Goals, Systems and Capabilities. Continuous evaluation, governance, observability and feedback wrap the whole lifecycle."
        className="mx-auto block h-auto w-full max-w-[520px]"
        style={{ fontFamily: "inherit" }}
      >
        {/* governance ring + caption + loop label, in the muted tone */}
        <g className="fill-muted-foreground stroke-border">
          <rect
            x="8"
            y="8"
            width="544"
            height="454"
            rx="26"
            fill="none"
            strokeWidth="2"
            strokeDasharray="6 7"
          />
          <text
            x="280"
            y="452"
            textAnchor="middle"
            fontSize="13"
            className="fill-muted-foreground"
            stroke="none"
          >
            Continuous evaluation · Governance · Observability · Feedback
          </text>
          <text
            x="520"
            y="230"
            transform="rotate(90 520 230)"
            textAnchor="middle"
            fontSize="12"
            className="fill-muted-foreground"
            stroke="none"
          >
            outcomes feed back
          </text>
        </g>

        {/* layer lines (amber Routines -> Outcomes drawn first, under the diamond) */}
        <path d="M280 300 V380" stroke={LAYER.routines} strokeWidth="10" strokeLinecap="round" />
        <path
          d="M280 70 V110 L170 190 V230 L280 300"
          fill="none"
          stroke={LAYER.systems}
          strokeWidth="10"
          strokeLinejoin="round"
          strokeLinecap="round"
        />
        <path
          d="M280 70 V110 L390 190 V230 L280 300"
          fill="none"
          stroke={LAYER.capabilities}
          strokeWidth="10"
          strokeLinejoin="round"
          strokeLinecap="round"
        />
        <path d="M280 70 V100" stroke={LAYER.goals} strokeWidth="10" strokeLinecap="round" />

        {/* feedback loop: leaves Outcomes, up the right side, back into Goals */}
        <g className="stroke-foreground">
          <path
            d="M300 380 H508 V70 H306"
            fill="none"
            strokeWidth="5"
            strokeLinecap="round"
            strokeDasharray="2 12"
          />
          <path
            d="M320 62 L304 70 L320 78"
            fill="none"
            strokeWidth="4"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
        </g>

        {/* stations */}
        <g strokeWidth="6" className="fill-background">
          <circle cx="280" cy="70" r="17" stroke={LAYER.goals} />
          <circle cx="170" cy="210" r="17" stroke={LAYER.systems} />
          <circle cx="390" cy="210" r="17" stroke={LAYER.capabilities} />
          <circle cx="280" cy="310" r="17" stroke={LAYER.routines} />
          <circle cx="280" cy="380" r="19" className="fill-foreground stroke-foreground" />
        </g>

        {/* labels */}
        <g className="fill-foreground" style={{ fontFamily: "inherit" }}>
          <text x="252" y="64" textAnchor="end" fontSize="17" fontWeight="500">Goals</text>
          <text x="142" y="204" textAnchor="end" fontSize="17" fontWeight="500">Systems</text>
          <text x="418" y="204" fontSize="17" fontWeight="500">Capabilities</text>
          <text x="308" y="306" fontSize="17" fontWeight="500">Routines</text>
          <text x="252" y="376" textAnchor="end" fontSize="17" fontWeight="500">Outcomes</text>
        </g>
        <g className="fill-muted-foreground" style={{ fontFamily: "inherit" }}>
          <text x="252" y="82" textAnchor="end" fontSize="12.5">Intent and problem</text>
          <text x="142" y="222" textAnchor="end" fontSize="12.5">Environment</text>
          <text x="418" y="222" fontSize="12.5">Intelligence</text>
          <text x="308" y="324" fontSize="12.5">Execution patterns</text>
          <text x="252" y="394" textAnchor="end" fontSize="12.5">Value and impact</text>
        </g>
      </svg>
    </figure>
  );
};

export default AOSLifecycleDiagram;
