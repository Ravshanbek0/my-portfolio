import { Link } from 'react-router-dom'
import { useLang } from '../i18n/LangContext'
import { experienceSorted, hasCase, projectsSorted, skillById, snapshot, techSkills } from '../data'
import { yearsSince } from '../lib/dates'

const CORE = ['python', 'django', 'postgresql', 'react']

function PinIcon() {
  return (
    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.75" aria-hidden="true">
      <path d="M12 21s7-6.2 7-11.5A7 7 0 0 0 5 9.5C5 14.8 12 21 12 21z" />
      <circle cx="12" cy="9.5" r="2.5" />
    </svg>
  )
}

function initials(name: string): string {
  const parts = name.trim().split(/\s+/).filter(Boolean)
  return (parts[0]?.[0] ?? '') + (parts[1]?.[0] ?? '')
}

export function Hero() {
  const { lang, t, tr } = useLang()
  const { profile } = snapshot
  const cases = projectsSorted.filter(hasCase).length

  // "Fullstack dasturchi: Python/Django, PostgreSQL, React" → katta sarlavha + ikkinchi qator.
  const headline = tr(profile.headline)
  const colon = headline.indexOf(':')
  const role = colon > 0 ? headline.slice(0, colon).trim() : headline
  const stackLine = colon > 0 ? headline.slice(colon + 1).trim() : ''

  // Hammasi egasi bergan ma'lumotdan hisoblanadi (alohida qo'lda yoziladigan raqam yo'q).
  const current = experienceSorted.find((e) => e.kind === 'work' && e.start && !e.end)
  const firstStart = experienceSorted
    .filter((e) => e.kind === 'work' && e.start)
    .map((e) => e.start as string)
    .sort()[0]
  const years = firstStart ? yearsSince(firstStart) : 0
  const stats: Array<[string, string]> = [
    [String(projectsSorted.length), t.hero.stats.projects],
    [String(techSkills.length), t.hero.stats.skills],
    ...(years > 0 ? ([[`${years}+`, t.hero.stats.years]] as Array<[string, string]>) : []),
  ]
  const stack = CORE.map((id) => skillById.get(id)).filter(Boolean).map((s) => tr(s!.name))
  const location = tr(profile.location)

  return (
    <section className="relative isolate">
      <div className="hero-bg" aria-hidden="true" />
      <div className="mx-auto max-w-6xl px-4 pb-16 pt-14 sm:px-6 md:pb-20 md:pt-20">
        <div className="grid items-center gap-14 lg:grid-cols-[minmax(0,7fr)_minmax(0,5fr)] lg:gap-10">
          <div className="rise">
            {current && (
              <p className="mb-7 inline-flex items-center gap-2.5 rounded-full border border-line bg-surface/70 py-1.5 pl-3.5 pr-4 text-sm text-muted backdrop-blur">
                <span aria-hidden="true" className="pulse-dot h-2 w-2 rounded-full bg-accent" />
                {t.hero.now(current.organization)}
              </p>
            )}
            <h1 className="text-5xl font-semibold leading-[1.02] tracking-tight sm:text-6xl md:text-7xl">
              {role}
              {stackLine && (
                <>
                  <span className="sr-only">: </span>
                  <span className="mt-5 block text-2xl font-medium leading-snug tracking-tight text-muted sm:text-3xl">
                    {stackLine}
                  </span>
                </>
              )}
            </h1>
            <p className="mt-7 max-w-xl text-lg text-muted">{t.hero.lead(projectsSorted.length, cases)}</p>
            <div className="mt-10 flex flex-wrap gap-3">
              <Link to={`/${lang}#projects`} className="btn btn-primary">
                {cases > 0 ? t.hero.ctaWork : t.hero.ctaProjects}
                <span aria-hidden="true">→</span>
              </Link>
              <Link to={`/${lang}#contact`} className="btn btn-ghost">
                {t.hero.ctaContact}
              </Link>
              <Link to={`/${lang}/cv`} className="btn btn-ghost">
                {t.hero.ctaCv}
              </Link>
            </div>
          </div>

          <aside aria-label={t.hero.summary} className="rise grid grid-cols-3 gap-3">
            <div className="card col-span-3 flex items-center gap-4 p-5">
              <span
                aria-hidden="true"
                className="grid h-14 w-14 shrink-0 place-items-center rounded-2xl bg-accent-soft font-mono text-lg font-semibold uppercase text-accent"
              >
                {initials(profile.full_name) || '·'}
              </span>
              <div className="min-w-0">
                <p className="truncate text-lg font-semibold tracking-tight">
                  {profile.full_name || t.brandFallback}
                </p>
                {location && (
                  <p className="mt-0.5 flex items-center gap-1.5 text-sm text-muted">
                    <PinIcon />
                    {location}
                  </p>
                )}
              </div>
            </div>

            <div className="card col-span-3 p-5">
              <p className="font-mono text-xs uppercase tracking-widest text-muted">{t.hero.stackLabel}</p>
              <ul className="mt-3 flex flex-wrap gap-2">
                {stack.map((s) => (
                  <li
                    key={s}
                    className="inline-flex items-center gap-2 rounded-full border border-line bg-surface-2 px-3 py-1 text-sm"
                  >
                    <span aria-hidden="true" className="h-1.5 w-1.5 rounded-full bg-accent" />
                    {s}
                  </li>
                ))}
              </ul>
            </div>

            <dl className={`col-span-3 grid gap-3 ${stats.length === 3 ? 'grid-cols-3' : 'grid-cols-2'}`}>
              {stats.map(([value, label]) => (
                <div key={label} className="card flex flex-col justify-between gap-6 p-5">
                  <dd className="order-2 text-3xl font-semibold tracking-tight tabular-nums">{value}</dd>
                  <dt className="order-1 text-sm leading-snug text-muted">{label}</dt>
                </div>
              ))}
            </dl>
          </aside>
        </div>
      </div>
    </section>
  )
}
