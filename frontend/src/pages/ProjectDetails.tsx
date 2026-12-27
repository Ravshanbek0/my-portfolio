import { Link } from 'react-router-dom'
import { useLang } from '../i18n/LangContext'
import { hasPage, projectsSorted, skillById } from '../data'
import { useMeta } from '../lib/useMeta'
import { Prose } from '../components/Prose'
import { Shot } from '../components/Shot'
import type { Project } from '../types'

/**
 * Case study'si yo'q loyihaning tushuntirish sahifasi (`/<til>/projects/<slug>`).
 * Matn `Project.description` dan keladi (admin'da tahrirlanadi), shu yerda faqat chiqariladi.
 */
export function ProjectDetails({ project }: { project: Project }) {
  const { lang, t, tr } = useLang()
  const title = tr(project.title)
  const summary = tr(project.summary)
  const role = tr(project.role)
  const text = tr(project.description)
  const others = projectsSorted.filter((p) => p.slug !== project.slug && hasPage(p))
  const links = (['live', 'source', 'docs'] as const).filter((k) => !!project.links[k])

  useMeta(`${title} | ${t.projects.detailsTag}`, summary || undefined)

  return (
    <article className="mx-auto max-w-6xl px-4 pb-28 pt-10 sm:px-6">
      <Link
        to={`/${lang}#projects`}
        className="inline-flex items-center gap-2 rounded-full border border-line px-4 py-2 text-sm text-muted transition-colors hover:text-ink"
      >
        <span aria-hidden="true">←</span>
        {t.caseStudy.back}
      </Link>

      <header className="mb-12 mt-10 max-w-3xl">
        <p className="mb-5 font-mono text-xs uppercase tracking-widest text-accent">{t.projects.detailsTag}</p>
        <h1 className="text-4xl font-semibold tracking-tight md:text-6xl">{title}</h1>
        {summary && <p className="mt-6 max-w-prose text-lg text-muted">{summary}</p>}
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
          {project.status && (
            <div className="flex gap-2">
              <dt>{t.projects.statusLabel}:</dt>
              <dd className="text-ink">{t.projects.status[project.status]}</dd>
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
        {links.length > 0 && (
          <div className="mt-8">
            <ul className="flex flex-wrap gap-3">
              {links.map((k, i) => (
                <li key={k}>
                  <a
                    href={project.links[k] as string}
                    target="_blank"
                    rel="noreferrer noopener"
                    className={`btn ${i === 0 ? 'btn-primary' : 'btn-ghost'}`}
                  >
                    {t.projects.links[k]}
                    <span aria-hidden="true">↗</span>
                  </a>
                </li>
              ))}
            </ul>
            {project.links.live && <p className="mt-4 max-w-prose text-sm text-muted">{t.projects.coldStart}</p>}
          </div>
        )}
      </header>

      <div className="card mb-12 p-4 sm:p-8">
        <Shot project={project} eager internal={false} />
      </div>

      {text && (
        <div className="card p-6 md:p-10">
          <Prose text={text} />
        </div>
      )}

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
