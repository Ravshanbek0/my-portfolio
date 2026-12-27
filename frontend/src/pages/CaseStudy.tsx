import type { ReactNode } from 'react'
import { Link, useParams } from 'react-router-dom'
import { useLang } from '../i18n/LangContext'
import { hasCase, projectsSorted, skillById } from '../data'
import { useMeta } from '../lib/useMeta'
import { Diagram } from '../components/Diagram'
import { Rich } from '../components/Rich'
import { Shot } from '../components/Shot'
import { NotFound } from './NotFound'

function SubHeading({ index, id, children }: { index: number; id: string; children: ReactNode }) {
  return (
    <header className="mb-8">
      <p aria-hidden="true" className="mb-3 flex items-center gap-3 font-mono text-sm text-accent">
        {String(index).padStart(2, '0')}
        <span className="h-px w-10 bg-line-strong" />
      </p>
      <h2 id={id} className="text-2xl font-semibold tracking-tight md:text-4xl">
        {children}
      </h2>
    </header>
  )
}

export function CaseStudy() {
  const { slug } = useParams()
  const { lang, t, tr } = useLang()
  const project = projectsSorted.find((p) => p.slug === slug)
  const cs = project?.case_study
  const open = project ? hasCase(project) : false

  useMeta(project ? `${tr(project.title)} | ${t.projects.caseTag}` : t.notFound.title, project ? tr(project.summary) : undefined)

  if (!project || !cs || !open) return <NotFound />

  const steps = cs.data_flow[lang].length ? cs.data_flow[lang] : cs.data_flow[lang === 'uz' ? 'en' : 'uz']
  const others = projectsSorted.filter((p) => p.slug !== project.slug && hasCase(p))
  const role = tr(project.role)

  return (
    <article className="mx-auto max-w-6xl px-4 pb-28 pt-10 sm:px-6">
      <Link
        to={`/${lang}#projects`}
        className="inline-flex items-center gap-2 rounded-full border border-line px-4 py-2 text-sm text-muted transition-colors hover:text-ink"
      >
        <span aria-hidden="true">←</span>
        {t.caseStudy.back}
      </Link>

      <header className="mb-14 mt-10 max-w-3xl">
        <p className="mb-5 flex flex-wrap items-center gap-3 font-mono text-xs uppercase tracking-widest text-accent">
          {t.projects.caseTag}
        </p>
        <h1 className="text-4xl font-semibold tracking-tight md:text-6xl">{tr(project.title)}</h1>
        {tr(project.summary) && <p className="mt-6 max-w-prose text-lg text-muted">{tr(project.summary)}</p>}
        <dl className="mt-7 flex flex-wrap items-center gap-x-8 gap-y-3 text-sm text-muted">
          {role && (
            <div className="flex gap-2">
              <dt>{t.projects.role}:</dt>
              <dd className="text-ink">{role}</dd>
            </div>
          )}
          {project.year && (
            <div className="flex gap-2">
              <dt>{t.projects.year}:</dt>
              <dd className="text-ink">{project.year}</dd>
            </div>
          )}
          <div className="flex flex-wrap gap-1.5">
            <dt className="sr-only">{t.projects.stack}</dt>
            {project.skills.map((id) => {
              const s = skillById.get(id)
              return s ? (
                <dd key={id} className="chip">
                  {tr(s.name)}
                </dd>
              ) : null
            })}
          </div>
        </dl>
      </header>

      <div className="card mb-20 p-4 sm:p-8">
        <Shot project={project} eager internal={false} />
      </div>

      <section aria-labelledby="cs-architecture" className="mb-20">
        <SubHeading index={1} id="cs-architecture">
          {t.caseStudy.architecture}
        </SubHeading>
        <div className="card p-4 md:p-8">
          <div className="overflow-x-auto" tabIndex={0} role="region" aria-label={t.caseStudy.diagramTitle(tr(project.title))}>
            <Diagram
              nodes={cs.architecture.nodes}
              edges={cs.architecture.edges}
              title={t.caseStudy.diagramTitle(tr(project.title))}
            />
          </div>
        </div>
      </section>

      <section aria-labelledby="cs-flow" className="mb-20">
        <SubHeading index={2} id="cs-flow">
          {t.caseStudy.dataFlow}
        </SubHeading>
        <ol className="max-w-3xl border-l border-line-strong">
          {steps.map((step, i) => (
            <li key={i} className="relative grid grid-cols-[2rem_1fr] gap-2 py-3.5 pl-6 sm:grid-cols-[3rem_1fr] sm:pl-8">
              <span aria-hidden="true" className="absolute -left-[6px] top-[1.4rem] h-[11px] w-[11px] rounded-full border-2 border-bg bg-accent" />
              <span aria-hidden="true" className="font-mono text-sm text-accent">
                {String(i + 1).padStart(2, '0')}
              </span>
              <p>
                <Rich text={step} />
              </p>
            </li>
          ))}
        </ol>
      </section>

      <div className="grid gap-5 lg:grid-cols-2">
        <section aria-labelledby="cs-challenge" className="card p-6 md:p-10">
          <SubHeading index={3} id="cs-challenge">
            {t.caseStudy.challenge}
          </SubHeading>
          <p className="max-w-prose text-lg leading-relaxed">
            <Rich text={tr(cs.challenge)} />
          </p>
        </section>
        <section
          aria-labelledby="cs-solution"
          className="card p-6 md:p-10"
          style={{ backgroundImage: 'radial-gradient(70% 60% at 100% 0%, var(--glow), transparent)' }}
        >
          <SubHeading index={4} id="cs-solution">
            {t.caseStudy.solution}
          </SubHeading>
          <p className="max-w-prose text-lg leading-relaxed">
            <Rich text={tr(cs.solution)} />
          </p>
        </section>
      </div>

      {others.length > 0 && (
        <nav aria-label={t.projects.title} className="mt-24 border-t border-line pt-8">
          <ul className="flex flex-wrap gap-3">
            {others.map((p) => (
              <li key={p.slug}>
                <Link to={`/${lang}/projects/${p.slug}`} className="btn btn-ghost">
                  {tr(p.title)}
                  <span aria-hidden="true">→</span>
                </Link>
              </li>
            ))}
          </ul>
        </nav>
      )}
    </article>
  )
}
