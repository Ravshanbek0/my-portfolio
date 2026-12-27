import { useLang } from '../i18n/LangContext'
import { API_BASE, SOURCE_URL } from '../lib/env'
import type { DiagramEdge, DiagramNode } from '../types'
import { Diagram } from './Diagram'
import { SectionHeading } from './SectionHeading'

// Saytning o'z arxitekturasi. Tugunlar faqat haqiqatan mavjud yoki rejalashtirilgan
// (docs/phase-1-design.md) qismlarni ko'rsatadi.
const nodes: DiagramNode[] = [
  { id: 'visitor', kind: 'client', x: 0, y: 0, label: { uz: 'Tashrif buyuruvchi', en: 'Visitor' } },
  { id: 'static', kind: 'service', x: 1, y: 0, label: { uz: 'Vercel: statik sayt', en: 'Vercel: static site' } },
  { id: 'build', kind: 'worker', x: 2, y: 0, label: { uz: 'Build: snapshot olish', en: 'Build: fetch snapshot' } },
  { id: 'admin', kind: 'api', x: 3, y: 0, label: { uz: 'Django admin + 2FA', en: 'Django admin + 2FA' } },
  { id: 'api', kind: 'api', x: 2, y: 1, label: { uz: 'Django REST API', en: 'Django REST API' } },
  { id: 'db', kind: 'db', x: 3, y: 1, label: { uz: 'PostgreSQL', en: 'PostgreSQL' } },
  { id: 'telegram', kind: 'external', x: 2, y: 2, label: { uz: 'Telegram bot', en: 'Telegram bot' } },
]

const edges: DiagramEdge[] = [
  { from: 'visitor', to: 'static', label: { uz: 'oʻqish', en: 'read' } },
  { from: 'build', to: 'static', label: { uz: 'snapshot', en: 'snapshot' } },
  { from: 'build', to: 'api', label: { uz: 'GET', en: 'GET' } },
  { from: 'visitor', to: 'api', label: { uz: 'kontakt formasi', en: 'contact form' } },
  { from: 'api', to: 'db', label: { uz: 'yozish', en: 'write' } },
  { from: 'api', to: 'telegram', label: { uz: 'xabar', en: 'notify' } },
  { from: 'admin', to: 'db', label: { uz: 'kontent', en: 'content' } },
]

export function HowBuilt({ index }: { index: number }) {
  const { t } = useLang()
  const docsUrl = API_BASE ? `${API_BASE}/api/docs/` : ''

  // Manzili berilmagan havola ko'rsatilmaydi (masalan manba kodi repo yuklanmaguncha).
  const links = ([
    [t.built.source, SOURCE_URL],
    [t.built.apiDocs, docsUrl],
  ] as Array<[string, string]>).filter(([, href]) => !!href)

  return (
    <section id="built">
      <div className="mx-auto max-w-6xl px-4 py-16 sm:px-6 md:py-24">
        <SectionHeading index={index} title={t.built.title} intro={t.built.intro} />

        <div className="card p-4 md:p-8">
          <div className="overflow-x-auto" tabIndex={0} role="region" aria-label={t.built.diagramTitle}>
            <Diagram nodes={nodes} edges={edges} title={t.built.diagramTitle} />
          </div>
        </div>

        <ol className="mt-5 grid gap-5 md:grid-cols-3">
          {t.built.points.map((p, i) => (
            <li key={i} className="card flex flex-col gap-3 p-6">
              <span aria-hidden="true" className="font-mono text-sm text-accent">
                {String(i + 1).padStart(2, '0')}
              </span>
              <span className="text-muted">{p}</span>
            </li>
          ))}
        </ol>

        {links.length > 0 && (
          <ul className="mt-8 flex flex-wrap gap-3">
            {links.map(([label, href]) => (
              <li key={label}>
                <a href={href} target="_blank" rel="noreferrer" className="btn btn-ghost">
                  {label}
                  <span aria-hidden="true">↗</span>
                </a>
              </li>
            ))}
          </ul>
        )}
      </div>
    </section>
  )
}
