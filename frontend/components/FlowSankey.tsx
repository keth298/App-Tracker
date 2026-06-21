// frontend/components/FlowSankey.tsx
"use client";
import { useMemo } from "react";
import { sankey, sankeyLinkHorizontal, SankeyGraph } from "d3-sankey";
import { Application } from "@/lib/api";

interface Props {
  apps: Application[];
}

// Node indices for the cumulative funnel.
const NODES = ["Applied", "OA", "Interview", "Offer", "Rejected", "Waiting"] as const;

type SNode = { name: string };
type SLink = { source: number; target: number; value: number };

const GREEN = "#22c55e";
const RED = "#ef4444";

export function FlowSankey({ apps }: Props) {
  const counts = useMemo(() => {
    const c = { applied: 0, oa: 0, interview: 0, offer: 0, rejected: 0 };
    for (const a of apps) {
      if (a.status in c) (c as Record<string, number>)[a.status] += 1;
    }
    // saved rows (not yet applied) are excluded from the funnel.
    const total = c.applied + c.oa + c.interview + c.offer + c.rejected;
    const reachedOA = c.oa + c.interview + c.offer;
    const reachedInterview = c.interview + c.offer;
    const reachedOffer = c.offer;
    return {
      total,
      reachedOA,
      reachedInterview,
      reachedOffer,
      rejected: c.rejected,
      waiting: c.applied,
    };
  }, [apps]);

  const width = 760;
  const height = 360;

  const graph = useMemo<SankeyGraph<SNode, SLink> | null>(() => {
    if (counts.total === 0) return null;
    const nodes: SNode[] = NODES.map((name) => ({ name }));
    const rawLinks: SLink[] = [
      { source: 0, target: 1, value: counts.reachedOA },     // Applied -> OA
      { source: 1, target: 2, value: counts.reachedInterview }, // OA -> Interview
      { source: 2, target: 3, value: counts.reachedOffer },  // Interview -> Offer
      { source: 0, target: 4, value: counts.rejected },      // Applied -> Rejected
      { source: 0, target: 5, value: counts.waiting },       // Applied -> Waiting
    ].filter((l) => l.value > 0);

    const layout = sankey<SNode, SLink>()
      .nodeWidth(16)
      .nodePadding(18)
      .extent([
        [8, 8],
        [width - 8, height - 8],
      ]);
    return layout({ nodes: nodes.map((d) => ({ ...d })), links: rawLinks.map((d) => ({ ...d })) });
  }, [counts]);

  if (!graph) {
    return (
      <div className="text-center py-16 text-gray-400">
        No applied/interviewed/offer/rejected rows in this term yet.
      </div>
    );
  }

  const linkPath = sankeyLinkHorizontal<SNode, SLink>();

  return (
    <div className="rounded-xl border border-gray-200 bg-white p-4 overflow-x-auto">
      <svg width={width} height={height} className="mx-auto">
        <g fill="none">
          {graph.links.map((link, i) => {
            // Rejection branch is red; everything else green.
            const targetName = (link.target as unknown as SNode).name;
            const color = targetName === "Rejected" ? RED : GREEN;
            return (
              <path
                key={i}
                d={linkPath(link) || undefined}
                stroke={color}
                strokeOpacity={0.4}
                strokeWidth={Math.max(1, link.width ?? 1)}
              />
            );
          })}
        </g>
        <g>
          {graph.nodes.map((node, i) => {
            const isRej = node.name === "Rejected";
            return (
              <g key={i}>
                <rect
                  x={node.x0}
                  y={node.y0}
                  width={(node.x1 ?? 0) - (node.x0 ?? 0)}
                  height={Math.max(1, (node.y1 ?? 0) - (node.y0 ?? 0))}
                  fill={isRej ? RED : GREEN}
                  rx={2}
                />
                <text
                  x={(node.x0 ?? 0) < width / 2 ? (node.x1 ?? 0) + 6 : (node.x0 ?? 0) - 6}
                  y={((node.y0 ?? 0) + (node.y1 ?? 0)) / 2}
                  dy="0.35em"
                  textAnchor={(node.x0 ?? 0) < width / 2 ? "start" : "end"}
                  className="fill-gray-700 text-xs"
                >
                  {node.name} {nodeValue(node)}
                </text>
              </g>
            );
          })}
        </g>
      </svg>
    </div>
  );
}

function nodeValue(node: { value?: number }): number {
  return Math.round(node.value ?? 0);
}
