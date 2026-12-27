/**
 * Loyiha tushuntirishi (`Project.description`): oddiy markdown'ning kichik qismi.
 * Qo'llab-quvvatlanadi: `## sarlavha`, `- ro'yxat`, `1. tartibli ro'yxat`, bo'sh qator bilan ajratilgan abzatslar.
 * Satr ichida faqat `kod` (qarang `components/Rich.tsx`). HTML hech qachon qabul qilinmaydi: matn React'da
 * oddiy matn sifatida chiqadi.
 */
export type Block =
  | { kind: 'heading'; text: string }
  | { kind: 'paragraph'; text: string }
  | { kind: 'list'; ordered: boolean; items: string[] }

export function parseBlocks(source: string): Block[] {
  const blocks: Block[] = []
  let paragraph: string[] = []
  let list: Extract<Block, { kind: 'list' }> | null = null

  const flushParagraph = () => {
    if (paragraph.length) blocks.push({ kind: 'paragraph', text: paragraph.join(' ') })
    paragraph = []
  }
  const flushList = () => {
    if (list) blocks.push(list)
    list = null
  }

  for (const raw of source.replace(/\r\n?/g, '\n').split('\n')) {
    const line = raw.trim()
    if (!line) {
      flushParagraph()
      flushList()
      continue
    }
    const heading = /^##\s+(.+)$/.exec(line)
    if (heading) {
      flushParagraph()
      flushList()
      blocks.push({ kind: 'heading', text: heading[1] })
      continue
    }
    const bullet = /^[-*]\s+(.+)$/.exec(line)
    const numbered = /^\d+[.)]\s+(.+)$/.exec(line)
    const item = bullet ?? numbered
    if (item) {
      flushParagraph()
      const ordered = !bullet
      if (list && list.ordered !== ordered) flushList()
      list ??= { kind: 'list', ordered, items: [] }
      list.items.push(item[1])
      continue
    }
    flushList()
    paragraph.push(line)
  }
  flushParagraph()
  flushList()
  return blocks
}

export interface Section {
  /** Sarlavhasiz kirish qismi uchun null. */
  title: string | null
  body: Exclude<Block, { kind: 'heading' }>[]
}

/** Bloklarni `## sarlavha` bo'yicha bo'limlarga ajratadi. */
export function toSections(blocks: Block[]): Section[] {
  const sections: Section[] = []
  for (const block of blocks) {
    if (block.kind === 'heading') {
      sections.push({ title: block.text, body: [] })
      continue
    }
    if (!sections.length) sections.push({ title: null, body: [] })
    sections[sections.length - 1].body.push(block)
  }
  return sections.filter((s) => s.title !== null || s.body.length > 0)
}
