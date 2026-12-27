import type { Experience } from '../types'

/** "2026-05" → "05.2026" */
export function fmtMonth(ym: string | null): string {
  if (!ym) return ''
  const [y, m] = ym.split('-')
  return m ? `${m}.${y}` : y
}

/**
 * Vaqt oralig'i matni. Ish uchun "05.2026 – hozir", taʼlim uchun faqat tugatgan oy.
 * Sana berilmagan bo'lsa bo'sh satr qaytadi.
 */
export function periodText(e: Experience, presentLabel: string): string {
  if (e.kind === 'education') return fmtMonth(e.end)
  if (!e.start) return ''
  return `${fmtMonth(e.start)} – ${e.end ? fmtMonth(e.end) : presentLabel}`
}

/** "YYYY-MM" dan hozirgacha to'liq o'tgan yillar soni. */
export function yearsSince(ym: string, now = new Date()): number {
  const [y, m] = ym.split('-').map(Number)
  if (!y || !m) return 0
  const months = (now.getFullYear() - y) * 12 + (now.getMonth() + 1 - m)
  return Math.max(0, Math.floor(months / 12))
}
