import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import { describe, it } from 'node:test'
import { parseBlocks, toSections } from '../src/lib/prose.ts'

const fixture = JSON.parse(await readFile(new URL('../src/data/snapshot.json', import.meta.url), 'utf8'))

describe('parseBlocks', () => {
  it('sarlavha, abzats, ro\'yxat va tartibli ro\'yxatni ajratadi', () => {
    const blocks = parseBlocks('## Bu nima\nBirinchi qator\nikkinchi qator\n\n- a\n- b\n\n1. bir\n2. ikki\n')
    assert.deepEqual(blocks, [
      { kind: 'heading', text: 'Bu nima' },
      { kind: 'paragraph', text: 'Birinchi qator ikkinchi qator' },
      { kind: 'list', ordered: false, items: ['a', 'b'] },
      { kind: 'list', ordered: true, items: ['bir', 'ikki'] },
    ])
  })

  it('sarlavha ro\'yxatni, ro\'yxat abzatsni to\'xtatadi (bo\'sh qatorsiz ham)', () => {
    const blocks = parseBlocks('matn\n## S\n- x\nmatn2')
    assert.deepEqual(
      blocks.map((b) => b.kind),
      ['paragraph', 'heading', 'list', 'paragraph'],
    )
  })

  it('CRLF va bo\'sh matn bilan ishlaydi', () => {
    assert.deepEqual(parseBlocks(''), [])
    assert.equal(parseBlocks('## A\r\n- x\r\n').length, 2)
  })

  it('HTML ni teg sifatida emas, oddiy matn sifatida qoldiradi', () => {
    const [block] = parseBlocks('<script>alert(1)</script>')
    assert.deepEqual(block, { kind: 'paragraph', text: '<script>alert(1)</script>' })
  })
})

describe('toSections', () => {
  it('sarlavhasiz kirishni alohida bo\'lim qiladi', () => {
    const sections = toSections(parseBlocks('kirish\n\n## A\nmatn'))
    assert.equal(sections.length, 2)
    assert.equal(sections[0].title, null)
    assert.equal(sections[1].title, 'A')
  })
})

describe('fixture tushuntirishlari', () => {
  it('jonli havolasi yo\'q har bir loyihada tushuntirish bor (rasm bosilganda borar joy bo\'lsin)', () => {
    for (const p of fixture.projects) {
      if (p.links.live) continue
      assert.ok(p.description.uz.trim() && p.description.en.trim(), `${p.slug}: tushuntirish yo'q`)
    }
  })

  it('har bir tushuntirish ikkala tilda ham bo\'limlarga ajraladi va bo\'limlar soni teng', () => {
    for (const p of fixture.projects) {
      if (!p.description.uz && !p.description.en) continue
      const uz = toSections(parseBlocks(p.description.uz))
      const en = toSections(parseBlocks(p.description.en))
      assert.ok(uz.length >= 2, `${p.slug}: uz bo'limlari kam`)
      assert.equal(uz.length, en.length, `${p.slug}: uz/en bo'limlar soni farq qiladi`)
    }
  })

  it('tushuntirishlarda maxfiy yoki haqiqiy mijoz belgilari yo\'q', () => {
    const banned = [/https?:\/\/\d{1,3}(\.\d{1,3}){3}/, /\b\d{1,3}(\.\d{1,3}){3}\b/, /@[a-z0-9._-]+\.[a-z]{2,}/i, /(token|parol|password|secret)\s*[:=]\s*\S/i]
    for (const p of fixture.projects) {
      for (const text of [p.description.uz, p.description.en]) {
        for (const re of banned) assert.ok(!re.test(text), `${p.slug}: ${re} topildi`)
      }
    }
  })
})
