import { Link } from 'react-router-dom'
import { useLang } from '../i18n/LangContext'
import { experienceSorted, snapshot } from '../data'
import { periodText } from '../lib/dates'
import { SectionHeading } from './SectionHeading'

export function About({ index }: { index: number }) {
  const { lang, t, tr } = useLang()
  const bio = tr(snapshot.profile.bio)

  return (
    <section id="about">
      <div className="mx-auto max-w-6xl px-4 py-16 sm:px-6 md:py-24">
        <div className="grid gap-14 lg:grid-cols-[minmax(0,5fr)_minmax(0,7fr)] lg:gap-20">
          <div>
            <SectionHeading index={index} title={t.about.title} />
            {bio && <p className="max-w-prose text-lg leading-relaxed">{bio}</p>}
            <Link to={`/${lang}/cv`} className="btn btn-ghost mt-8">
              {t.about.cvLink}
              <span aria-hidden="true">→</span>
            </Link>
          </div>

          {experienceSorted.length > 0 && (
            <div>
              <h3 className="mb-6 font-mono text-xs uppercase tracking-widest text-muted">{t.about.timeline}</h3>
              <ol className="relative ml-1.5 border-l border-line-strong">
                {experienceSorted.map((e) => {
                  const title = tr(e.title)
                  const note = tr(e.note)
                  const period = periodText(e, t.cv.present)
                  return (
                    <li key={`${e.organization}-${e.order}`} className="relative pb-9 pl-8 last:pb-0">
                      <span
                        aria-hidden="true"
                        className={`absolute -left-[6px] top-[0.45rem] h-[11px] w-[11px] rounded-full border-2 border-bg ${
                          e.kind === 'work' && !e.end ? 'bg-accent' : 'bg-line-strong'
                        }`}
                      />
                      <div className="flex flex-wrap items-baseline justify-between gap-x-4 gap-y-1">
                        <p className="text-lg font-semibold tracking-tight">
                          {e.organization}
                          {title && <span className="font-normal text-muted"> · {title}</span>}
                        </p>
                        {period && <p className="font-mono text-xs tabular-nums text-muted">{period}</p>}
                      </div>
                      {note && <p className="mt-1.5 max-w-prose text-muted">{note}</p>}
                      {e.projects.length > 0 && (
                        <ul aria-label={t.about.projectsLabel} className="mt-3 flex flex-wrap gap-1.5">
                          {e.projects.map((p) => (
                            <li key={p} className="chip">
                              {p}
                            </li>
                          ))}
                        </ul>
                      )}
                    </li>
                  )
                })}
              </ol>
            </div>
          )}
        </div>
      </div>
    </section>
  )
}
