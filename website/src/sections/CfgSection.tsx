import { useState } from 'react';
import { projectData } from '../data';
import type { FunctionCfg, ProgramCfgNode } from '../types';
import { SectionHeader } from '../components/SectionHeader';

interface NodePos { x: number; y: number }

function layoutBlocks(fn: FunctionCfg): Record<string, NodePos> {
  const ids = fn.nodes.map((n) => n.id);
  // Deterministic topological editorial layouts matching actual CFG structure
  if (ids.length === 1) return { [ids[0]]: { x: 180, y: 120 } };
  if (ids.length === 4 && ids.includes('if.then') && ids.includes('if.else')) {
    return { entry: { x: 180, y: 48 }, 'if.then': { x: 84, y: 146 }, 'if.else': { x: 276, y: 146 }, 'if.end': { x: 180, y: 244 } };
  }
  if (ids.length === 3 && ids.includes('if.then') && ids.includes('if.end')) {
    return { entry: { x: 180, y: 48 }, 'if.then': { x: 96, y: 146 }, 'if.end': { x: 180, y: 244 } };
  }
  const map: Record<string, NodePos> = {};
  ids.forEach((id, i) => { map[id] = { x: 180, y: 50 + i * (190 / Math.max(1, ids.length - 1)) }; });
  return map;
}

function CfgCanvas({
  title,
  subtitle,
  fn,
  accentColor,
  onSelectNode,
  selectedNode,
}: {
  title: string;
  subtitle: string;
  fn: FunctionCfg;
  accentColor: string;
  onSelectNode: (node: ProgramCfgNode | null) => void;
  selectedNode: string | null;
}) {
  const pos = layoutBlocks(fn);
  const w = 114;
  const h = 48;
  const markerId = `cfg-arr-${title.replace(/[^a-zA-Z0-9]/g, '')}`;

  const inDeg: Record<string, number> = {};
  const outDeg: Record<string, number> = {};
  fn.nodes.forEach((n) => { inDeg[n.id] = 0; outDeg[n.id] = 0; });
  fn.edges.forEach((e) => {
    outDeg[e.source] = (outDeg[e.source] ?? 0) + 1;
    inDeg[e.target] = (inDeg[e.target] ?? 0) + 1;
  });

  return (
    <div style={{ border: '1px solid var(--border)', background: 'var(--bg)', padding: '1.15rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', gap: '0.5rem', marginBottom: '0.35rem' }}>
        <div className="font-mono" style={{ fontSize: '0.8rem', color: 'var(--text)', fontWeight: 500 }}>{title}</div>
        <span className="tag" style={{ borderColor: accentColor, color: accentColor }}>
          M = {fn.cyclomatic_complexity}
        </span>
      </div>
      <div className="font-mono" style={{ fontSize: '0.68rem', color: 'var(--muted)', marginBottom: '0.85rem' }}>{subtitle}</div>

      <svg viewBox="0 0 360 292" width="100%" style={{ background: '#0A0B0E', border: '1px solid var(--border-subtle)' }} role="img" aria-label={`Control flow graph for ${title}`}>
        <defs>
          <marker id={markerId} viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">
            <path d="M0 1L10 5L0 9z" fill={accentColor} />
          </marker>
        </defs>

        {fn.edges.map((e, i) => {
          const s = pos[e.source];
          const t = pos[e.target];
          if (!s || !t) return null;
          // Direct skip edge on triangle CFG (entry -> if.end) curves gracefully to the right
          const isSkip = e.source === 'entry' && e.target === 'if.end';
          const pathD = isSkip
            ? `M ${s.x + 28} ${s.y + h / 2} C ${s.x + 128} ${s.y + 60}, ${t.x + 128} ${t.y - 60}, ${t.x + 28} ${t.y - h / 2 - 2}`
            : `M ${s.x} ${s.y + h / 2} L ${t.x} ${t.y - h / 2 - 2}`;
          const lblX = isSkip ? s.x + 98 : (s.x + t.x) / 2 + (t.x < s.x ? -18 : t.x > s.x ? 18 : 0);
          const lblY = (s.y + t.y) / 2;
          const edgeLbl =
            fn.edges.filter((x) => x.source === e.source).length === 2
              ? e.target === 'if.then' ? 'T' : 'F'
              : '';
          return (
            <g key={i}>
              <path d={pathD} fill="none" stroke={accentColor} strokeWidth="1.4" opacity="0.85" markerEnd={`url(#${markerId})`} />
              {edgeLbl && (
                <text x={lblX} y={lblY} textAnchor="middle" fill="#D6A96C" fontFamily="IBM Plex Mono" fontSize="10" fontWeight="600">
                  {edgeLbl}
                </text>
              )}
            </g>
          );
        })}

        {fn.nodes.map((node) => {
          const p = pos[node.id];
          const isSel = selectedNode === node.id;
          return (
            <g
              key={node.id}
              style={{ cursor: 'pointer' }}
              onClick={() => onSelectNode(isSel ? null : node)}
              onMouseEnter={() => onSelectNode(node)}
            >
              <rect
                x={p.x - w / 2}
                y={p.y - h / 2}
                width={w}
                height={h}
                fill={isSel ? 'rgba(214,169,108,0.16)' : '#171A20'}
                stroke={isSel ? '#D6A96C' : accentColor}
                strokeWidth={isSel ? 1.8 : 1.1}
              />
              <text x={p.x} y={p.y - 4} textAnchor="middle" fill="#F1EFE9" fontFamily="IBM Plex Mono" fontSize="11.5" fontWeight="500">
                {node.id}
              </text>
              <text x={p.x} y={p.y + 13} textAnchor="middle" fill="#A2A5AB" fontFamily="IBM Plex Mono" fontSize="9">
                {node.num_instructions} inst · {node.terminator}
              </text>
            </g>
          );
        })}
      </svg>

      {/* Handshaking metrics strip */}
      <div
        className="font-mono"
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(4, minmax(0, 1fr))',
          gap: '0.5rem',
          marginTop: '0.85rem',
          paddingTop: '0.75rem',
          borderTop: '1px solid var(--border-subtle)',
          fontSize: '0.7rem',
        }}
      >
        <div><span style={{ color: 'var(--muted)' }}>Blocks </span><strong style={{ color: 'var(--text)' }}>{fn.num_basic_blocks}</strong></div>
        <div><span style={{ color: 'var(--muted)' }}>Edges </span><strong style={{ color: 'var(--text)' }}>{fn.num_cfg_edges}</strong></div>
        <div><span style={{ color: 'var(--muted)' }}>Density </span><strong style={{ color: 'var(--tech)' }}>{fn.cfg_density.toFixed(3)}</strong></div>
        <div><span style={{ color: 'var(--muted)' }}>Σdeg </span><strong style={{ color: 'var(--accent)' }}>{fn.total_predecessors}={fn.total_successors}={fn.num_cfg_edges}</strong></div>
      </div>

      {selectedNode && pos[selectedNode] && (() => {
        const n = fn.nodes.find((x) => x.id === selectedNode)!;
        return (
          <div className="font-mono" style={{ marginTop: '0.65rem', padding: '0.45rem 0.65rem', background: 'rgba(214,169,108,0.08)', borderLeft: '2px solid var(--accent)', fontSize: '0.7rem', color: 'var(--text-2)' }}>
            <strong style={{ color: 'var(--text)' }}>%{n.id}</strong> · {n.num_instructions} instructions · terminator <code>{n.terminator}</code> · in={inDeg[n.id]} out={outDeg[n.id]}
          </div>
        );
      })()}
    </div>
  );
}

export function CfgSection() {
  const [opt, setOpt] = useState<'o0' | 'o2'>('o0');
  const [nodeP7, setNodeP7] = useState<ProgramCfgNode | null>(null);
  const [nodeP8, setNodeP8] = useState<ProgramCfgNode | null>(null);

  const p7 = projectData.programs.find((p) => p.id === 'P7')!;
  const p8 = projectData.programs.find((p) => p.id === 'P8')!;
  const fn7 = (opt === 'o0' ? p7.cfgO0 : p7.cfgO2).functions.find((f) => f.is_main === 0)!;
  const fn8 = (opt === 'o0' ? p8.cfgO0 : p8.cfgO2).functions.find((f) => f.is_main === 0)!;

  return (
    <section id="cfg" className="band">
      <div className="container">
        <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'flex-end', justifyContent: 'space-between', gap: '1.5rem', marginBottom: '2.25rem' }}>
          <div style={{ maxWidth: '64ch' }}>
            <SectionHeader
              index="05"
              label="Control Flow Graph Analysis"
              title={<>Same semantics, <em>different topology</em>.</>}
              lead="Rendered straight from NetworkX-verified CFG JSON exports. Hover any basic block to inspect its terminator and degrees—then switch to -O2 to watch LLVM collapse both Type-3 graphs into a single block."
            />
          </div>
          <div style={{ paddingBottom: '2.2rem' }}>
            <div className="seg-group" role="group" aria-label="CFG optimization level">
              <button type="button" className={`seg-btn ${opt === 'o0' ? 'seg-btn--active' : ''}`} onClick={() => { setOpt('o0'); setNodeP7(null); setNodeP8(null); }}>
                -O0 Topology
              </button>
              <button type="button" className={`seg-btn ${opt === 'o2' ? 'seg-btn--active' : ''}`} onClick={() => { setOpt('o2'); setNodeP7(null); setNodeP8(null); }}>
                -O2 Canonicalized
              </button>
            </div>
          </div>
        </div>

        <div className="split-2">
          <CfgCanvas
            title="P7 · find_maximum()"
            subtitle={opt === 'o0' ? 'if-else branch → 4-block diamond CFG' : 'canonicalized → 1 block calling @llvm.smax.i32'}
            fn={fn7}
            accentColor="#D6A96C"
            onSelectNode={setNodeP7}
            selectedNode={nodeP7?.id ?? null}
          />
          <CfgCanvas
            title="P8 · get_larger()"
            subtitle={opt === 'o0' ? 'single if update → 3-block triangle CFG' : 'canonicalized → 1 block calling @llvm.smax.i32'}
            fn={fn8}
            accentColor="#8EA6B8"
            onSelectNode={setNodeP8}
            selectedNode={nodeP8?.id ?? null}
          />
        </div>

        <div style={{ marginTop: '1.5rem', display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))', gap: '1.25rem' }}>
          <div className="note-rule">
            <strong>Directed Handshaking Invariant:</strong> Verified programmatically in <code>cfg_features.py</code> on every function:{' '}
            <code style={{ color: 'var(--accent)' }}>Σ in-degree = Σ out-degree = |E|</code>.
          </div>
          <div className="note-rule note-rule--tech">
            <strong>Why McCabe M matches:</strong> At <code>-O0</code>, P7 (4−4+2=2) and P8 (3−3+2=2) differ in block count and density
            (0.333 vs. 0.500), yet share identical cyclomatic complexity <strong>M = 2</strong>—one binary decision each. P1–P6 are all linear (1 block, 0 edges, M = 1).
          </div>
        </div>
      </div>
    </section>
  );
}
