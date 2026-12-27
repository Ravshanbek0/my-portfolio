import { Link } from 'react-router-dom'
import { useLang } from '../i18n/LangContext'
import { hasCase, hasDetails, projectsSorted, skillById } from '../data'
import type { Project } from '../types'
import { SectionHeading } from './SectionHeading'
import { Shot } from './Shot'

function StackChips({ project }: { project: Project }) {
  const { tr } = useLang()
  return (
    <ul className="flex flex-wrap gap-1.5">
      {project.skills.map((id) => {
        const s = skillById.get(id)
        return s ? (
          <li key={id} className="chip">
            {tr(s.name)}
          </li>
        ) : null
      })}
    </ul>
  )
}

function Meta({ project }: { project: Project }) {
  const { t, tr } = useLang()
  const role = tr(project.role)
  const items: Array<[string, string]> = []
  if (role) items.push([t.projects.role, role])
  if (project.year) items.push([t.projects.year, String(project.year)])
  if (project.status) items.push([t.projects.statusLabel, t.projects.status[project.status]])
  if (!items.length) return null
  return (
    <dl className="flex flex-wrap items-center gap-x-5 gap-y-1 text-sm text-muted">
      {items.map(([k, v]) => (
        <div key={k} className="flex gap-1.5">
          <dt>{k}:</dt>
          <dd className="text-ink">{v}</dd>
        </div>
      ))}
    </dl>
  )
}

/** Tashqi havolalar: faqat egasi bergan (null bo'lsa chiqmaydi). */
function Links({ project }: { project: Project }) {
  const { lang, t } = useLang()
  const items = (['live', 'source', 'docs'] as const)
    .map((k) => [k, project.links[k]] as const)
    .filter(([, url]) => !!url)
  // Case study'si bor loyihada alohida tugma bor; boshqalarda tushuntirish sahifasiga havola.
  const more = hasDetails(project) && !hasCase(project)
  if (!items.length && !more) return null
  return (
    <ul className="flex flex-wrap gap-x-5 gap-y-1 text-sm">
      {more && (
        <li>
          <Link
            to={`/${lang}/projects/${project.slug}`}
            className="inline-flex items-center gap-1 text-accent underline-offset-4 hover:underline"
          >
            {t.projects.details}
            <span aria-hidden="true">→</span>
          </Link>
        </li>
      )}
      {items.map(([k, url]) => (
        <li key={k}>
          <a
            href={url as string}
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center gap-1 text-accent underline-offset-4 hover:underline"
          >
            {t.projects.links[k]}
            <span aria-hidden="true">↗</span>
          </a>
        </li>
      ))}
    </ul>
  )
}

function MainCard({ project, n }: { project: Project; n: number }) {
  const { lang, t, tr } = useLang()
  const open = hasCase(project)
  const summary = tr(project.summary)
  const flip = n % 2 === 0

  return (
    <article className="card group overflow-hidden">
      <div className="grid lg:grid-cols-[minmax(0,5fr)_minmax(0,7fr)]">
        {/* Mobilda screenshot tepada, keng ekranda navbat bilan chap/o'ngda. */}
        <div className={`order-2 flex flex-col gap-5 p-6 md:p-10 ${flip ? 'lg:order-2' : 'lg:order-1'}`}>
          <p className="flex flex-wrap items-center gap-3 font-mono text-xs text-muted">
            <span aria-hidden="true" className="text-accent">
              {String(n).padStart(2, '0')}
            </span>
            <span className="uppercase tracking-widest">{t.projects.caseTag}</span>
          </p>
          <h3 className="text-3xl font-semibold tracking-tight md:text-4xl">{tr(project.title)}</h3>
          {summary && <p className="max-w-prose text-muted">{summary}</p>}
          <Meta project={project} />
          <StackChips project={project} />
          <Links project={project} />
          <div className="mt-auto pt-3">
            {open ? (
              <Link to={`/${lang}/projects/${project.slug}`} className="btn btn-primary">
                {t.projects.open}
                <span aria-hidden="true">→</span>
              </Link>
            ) : (
              <span className="text-sm text-muted">{t.caseStudy.pending}</span>
            )}
          </div>
        </div>
        <div
          className={`order-1 border-b border-line bg-surface-2/60 p-4 sm:p-8 lg:border-b-0 ${
            flip ? 'lg:order-1 lg:border-r' : 'lg:order-2 lg:border-l'
          }`}
        >
          <Shot project={project} eager={n === 1} />
        </div>
      </div>
    </article>
  )
}

function SmallCard({ project }: { project: Project }) {
  const { tr } = useLang()
  const summary = tr(project.summary)
  return (
    <article className="card card-hover group flex h-full flex-col overflow-hidden">
      <div className="border-b border-line bg-surface-2/60 p-3 sm:p-4">
        <Shot project={project} />
      </div>
      <div className="flex flex-1 flex-col gap-3 p-5 md:p-6">
        <h4 className="text-xl font-semibold tracking-tight">{tr(project.title)}</h4>
        {summary && <p className="text-sm text-muted">{summary}</p>}
        <Meta project={project} />
        <div className="mt-auto flex flex-col gap-3 pt-2">
          <StackChips project={project} />
          <Links project={project} />
        </div>
      </div>
    </article>
  )
}

/**
 * Kichik kartalar 6 ustunli to'rda: qator to'la bo'lsa 3 tadan, oxirgi qator to'lmasa
 * oxirgi 2 yoki 4 ta karta kengroq bo'lib, bo'sh katak qolmaydi.
 */
function spanClass(i: number, n: number): string {
  const rem = n % 3
  if (n === 1) return 'lg:col-span-6'
  if (n === 2) return 'lg:col-span-3'
  const wideFrom = rem === 0 ? n : n - (rem === 1 ? 4 : 2)
  return i >= wideFrom ? 'lg:col-span-3' : 'lg:col-span-2'
}

export function Projects({ index }: { index: number }) {
  const { t } = useLang()
  const mains = projectsSorted.filter((p) => p.is_main)
  const others = projectsSorted.filter((p) => !p.is_main)
  // Case study tasdiqlanmagan bo'lsa, "batafsil case study bilan" deb va'da bermaymiz.
  const anyCase = projectsSorted.some(hasCase)
  // Jonli havolasi bor loyihalar tekin serverda: birinchi ochilishda server uyg'onguncha kutish kerak.
  const anyLive = projectsSorted.some((p) => !!p.links.live)

  return (
    <section id="projects">
      <div className="mx-auto max-w-6xl px-4 py-16 sm:px-6 md:py-24">
        <SectionHeading index={index} title={t.projects.title} intro={anyCase ? t.projects.intro : undefined} />
        {anyLive && (
          <aside
            role="note"
            className="mb-8 flex items-start gap-4 rounded-2xl border border-accent/40 bg-accent-soft p-5 md:p-6"
          >
            <span
              aria-hidden="true"
              className="mt-0.5 grid h-7 w-7 shrink-0 place-items-center rounded-full bg-accent font-mono text-sm font-semibold text-accent-ink"
            >
              !
            </span>
            <div>
              <p className="font-mono text-xs uppercase tracking-widest text-accent">{t.projects.noteLabel}</p>
              <p className="mt-1.5 max-w-3xl text-sm text-ink md:text-base">{t.projects.coldStart}</p>
            </div>
          </aside>
        )}
        <div className="flex flex-col gap-6">
          {mains.map((p, i) => (
            <MainCard key={p.slug} project={p} n={i + 1} />
          ))}
        </div>

        {others.length > 0 && (
          <>
            <h3 className="mb-6 mt-20 font-mono text-xs uppercase tracking-widest text-muted">{t.projects.others}</h3>
            <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-6">
              {others.map((p, i) => (
                <div key={p.slug} className={spanClass(i, others.length)}>
                  <SmallCard project={p} />
                </div>
              ))}
            </div>
          </>
        )}
      </div>
    </section>
  )
}
