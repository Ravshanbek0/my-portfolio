import { useId } from 'react'
import type { DiagramEdge, DiagramNode, NodeKind } from '../types'
import { useLang } from '../i18n/LangContext'

// Mantiqiy to'r (x, y) piksellarga aylantiriladi. Qirralar to'g'ri yoki bir burchakli
// (avval vertikal, keyin gorizontal) bo'lib, oraliq tugunlardan o'tmaydi.
const W = 148
const H = 60
const GX = 96
const GY = 56
const PAD = 16

const TAG: Record<NodeKind, string> = {
  client: 'CLIENT',
  api: 'API',
  service: 'SERVICE',
  db: 'DB',
  external: 'EXTERNAL',
  worker: 'WORKER',
}

interface Pos {
  left: number
  top: number
  gx: number
  gy: number
}

function wrap(text: string, max = 18, lines = 2): string[] {
  const words = text.split(/\s+/)
  const out: string[] = []
  let line = ''
  for (const w of words) {
    const next = line ? `${line} ${w}` : w
    if (next.length > max && line) {
      out.push(line)
      line = w
    } else {
      line = next
    }
  }
  if (line) out.push(line)
  if (out.length > lines) {
    const kept = out.slice(0, lines)
    kept[lines - 1] = kept[lines - 1].replace(/.{0,1}$/, '…')
    return kept
  }
  return out
}

function route(a: Pos, b: Pos) {
  const acx = a.left + W / 2
  const acy = a.top + H / 2
  const bcx = b.left + W / 2
  const bcy = b.top + H / 2

  type Anchor = 'start' | 'middle' | 'end'

  if (a.gy === b.gy) {
    const right = b.left > a.left
    const sx = right ? a.left + W : a.left
    const ex = right ? b.left : b.left + W
    return { d: `M${sx} ${acy} L${ex} ${bcy}`, lx: (sx + ex) / 2, ly: acy - 8, anchor: 'middle' as Anchor }
  }
  if (a.gx === b.gx) {
    const down = b.top > a.top
    const sy = down ? a.top + H : a.top
    const ey = down ? b.top : b.top + H
    return { d: `M${acx} ${sy} L${bcx} ${ey}`, lx: acx + 8, ly: (sy + ey) / 2 + 4, anchor: 'start' as Anchor }
  }
  const down = b.top > a.top
  const sy = down ? a.top + H : a.top
  const right = bcx > acx
  const ex = right ? b.left : b.left + W
  return {
    d: `M${acx} ${sy} L${acx} ${bcy} L${ex} ${bcy}`,
    lx: (acx + ex) / 2,
    ly: bcy - 8,
    anchor: 'middle' as Anchor,
  }
}

interface Props {
  nodes: DiagramNode[]
  edges: DiagramEdge[]
  title: string
}

export function Diagram({ nodes, edges, title }: Props) {
  const { tr } = useLang()
  const uid = useId().replace(/:/g, '')
  const markerId = `arrow-${uid}`

  const cols = Math.max(...nodes.map((n) => n.x)) + 1
  const rows = Math.max(...nodes.map((n) => n.y)) + 1
  const width = PAD * 2 + cols * W + (cols - 1) * GX
  const height = PAD * 2 + rows * H + (rows - 1) * GY

  const pos = new Map<string, Pos>(
    nodes.map((n) => [n.id, { left: PAD + n.x * (W + GX), top: PAD + n.y * (H + GY), gx: n.x, gy: n.y }]),
  )
  const labelOf = new Map(nodes.map((n) => [n.id, tr(n.label)]))

  const description = edges
    .map((e) => {
      const l = e.label ? ` (${tr(e.label)})` : ''
      return `${labelOf.get(e.from)} ${e.bidirectional ? '↔' : '→'} ${labelOf.get(e.to)}${l}`
    })
    .join('; ')

  return (
    <svg
      viewBox={`0 0 ${width} ${height}`}
      className="block h-auto w-full"
      style={{ color: 'var(--muted)', minWidth: 760 }}
      role="img"
      aria-labelledby={`${markerId}-t ${markerId}-d`}
    >
      <title id={`${markerId}-t`}>{title}</title>
      <desc id={`${markerId}-d`}>{description}</desc>
      <defs>
        <marker
          id={markerId}
          viewBox="0 0 10 10"
          refX="9"
          refY="5"
          markerWidth="7"
          markerHeight="7"
          orient="auto-start-reverse"
        >
          <path d="M0 0 L10 5 L0 10 z" fill="currentColor" />
        </marker>
      </defs>

      {edges.map((e, i) => {
        const a = pos.get(e.from)
        const b = pos.get(e.to)
        if (!a || !b) return null
        const r = route(a, b)
        // Yozuv chizma chetidan chiqib kesilmasligi uchun: sig'masa chiziqning narigi tomoniga o'tkazamiz.
        const labelText = e.label ? tr(e.label) : ''
        const textWidth = labelText.length * 6.4
        if (r.anchor === 'start' && r.lx + textWidth > width - 4) {
          r.anchor = 'end'
          r.lx -= 16
        }
        return (
          <g key={`${e.from}-${e.to}-${i}`}>
            <path
              d={r.d}
              fill="none"
              stroke="currentColor"
              strokeWidth={1.5}
              strokeLinejoin="round"
              markerEnd={`url(#${markerId})`}
              markerStart={e.bidirectional ? `url(#${markerId})` : undefined}
            />
            {e.label && (
              <text
                x={r.lx}
                y={r.ly}
                textAnchor={r.anchor}
                fontSize="10.5"
                fill="var(--muted)"
                stroke="var(--surface)"
                strokeWidth="4"
                paintOrder="stroke"
                style={{ fontFamily: 'var(--font-mono)' }}
              >
                {tr(e.label)}
              </text>
            )}
          </g>
        )
      })}

      {nodes.map((n) => {
        const p = pos.get(n.id)!
        const accent = n.kind === 'api' || n.kind === 'worker'
        const stroke =
          n.kind === 'client' || n.kind === 'external'
            ? 'var(--line-strong)'
            : accent
              ? 'var(--accent)'
              : 'var(--muted)'
        const dash = n.kind === 'external' ? '4 3' : n.kind === 'worker' ? '6 3' : undefined
        const lines = wrap(tr(n.label))
        return (
          <g key={n.id}>
            <rect
              x={p.left}
              y={p.top}
              width={W}
              height={H}
              rx={12}
              fill={accent ? 'var(--accent-soft)' : 'var(--surface-2)'}
              stroke={stroke}
              strokeWidth={accent ? 1.5 : 1.25}
              strokeDasharray={dash}
            />
            <text
              x={p.left + 14}
              y={p.top + 20}
              fontSize="9.5"
              letterSpacing="0.08em"
              fill={accent ? 'var(--accent)' : 'var(--muted)'}
              style={{ fontFamily: 'var(--font-mono)' }}
            >
              {TAG[n.kind]}
            </text>
            {lines.map((line, i) => (
              <text
                key={i}
                x={p.left + 14}
                y={p.top + 38 + i * 15}
                fontSize="12.5"
                fontWeight="500"
                fill="var(--ink)"
                style={{ fontFamily: 'var(--font-sans)' }}
              >
                {line}
              </text>
            ))}
          </g>
        )
      })}
    </svg>
  )
}
