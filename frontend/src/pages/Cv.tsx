import type { ReactNode } from 'react'
import { Link } from 'react-router-dom'
import { useLang } from '../i18n/LangContext'
import { aiSkills, experienceSorted, projectsSorted, skillById, snapshot, techSkills } from '../data'
import type { Experience } from '../types'
import { useMeta } from '../lib/useMeta'
import { periodText } from '../lib/dates'

/*
  CV: saytdagi ma'lumotdan (snapshot) yig'iladi, shuning uchun alohida qo'lda yangilanmaydi.
  Varaq ranglari mavzuga bog'liq emas: ekranda ham, PDFda ham oq qog'oz.
  Faqat egasi bergan ma'lumot chiqadi; case study qoralamalari bu yerga kirmaydi.
*/

const INK = 'text-[#111827]'
const MUTED = 'text-[#4b5563]'
const LINK = 'text-[#1d4ed8] underline underline-offset-2'

const BACKEND_GROUP = ['backend', 'database', 'devops']

function Period({ e }: { e: Experience }) {
  const { t } = useLang()
  const text = periodText(e, t.cv.present)
  return text ? <span className={`font-mono text-[11px] ${MUTED}`}>{text}</span> : null
}

const WORK = experienceSorted.filter((e) => e.kind === 'work')
const EDUCATION = experienceSorted.filter((e) => e.kind === 'education')

function Heading({ id, children }: { id: string; children: ReactNode }) {
  return (
    <h2
      id={id}
      className="mb-3 border-b border-[#d1d5db] pb-1 font-mono text-[11px] font-medium uppercase tracking-widest text-[#1d4ed8] print:break-after-avoid"
    >
      {children}
    </h2>
  )
}

export function Cv() {
  const { lang, t, tr } = useLang()
  const { profile } = snapshot
  const name = profile.full_name || t.brandFallback
  const headline = tr(profile.headline)
  const bio = tr(profile.bio)
  const tg = profile.telegram_username.replace(/^@/, '')
  useMeta(`${name} | ${t.cv.title}`, headline)

  const contacts: ReactNode[] = [
    tr(profile.location),
    profile.public_email && (
      <a key="mail" href={`mailto:${profile.public_email}`} className={LINK}>
        {profile.public_email}
      </a>
    ),
    profile.github_url && (
      <a key="gh" href={profile.github_url} className={LINK}>
        {profile.github_url.replace(/^https?:\/\//, '')}
      </a>
    ),
    profile.linkedin_url && (
      <a key="in" href={profile.linkedin_url} className={LINK}>
        {profile.linkedin_url.replace(/^https?:\/\/(www\.)?/, '')}
      </a>
    ),
    tg && (
      <a key="tg" href={`https://t.me/${tg}`} className={LINK}>
        t.me/{tg}
      </a>
    ),
  ].filter(Boolean)

  const backend = techSkills.filter((s) => BACKEND_GROUP.includes(s.category))
  const frontend = techSkills.filter((s) => !BACKEND_GROUP.includes(s.category))

  return (
    <div className="mx-auto max-w-[54rem] px-4 pb-24 pt-10 sm:px-6 print:max-w-none print:p-0">
      <div className="flex flex-wrap items-center justify-between gap-3 print:hidden">
        <Link to={`/${lang}`} className="inline-flex items-center gap-2 py-2 font-mono text-sm text-muted hover:text-ink">
          <span aria-hidden="true">←</span>
          {t.cv.back}
        </Link>
        <div className="flex flex-wrap items-center gap-3">
          <span className="font-mono text-xs text-muted">{t.cv.printHint}</span>
          <button
            type="button"
            onClick={() => window.print()}
            className="btn btn-primary"
          >
            {t.cv.print}
          </button>
        </div>
      </div>

      <article
        aria-label={`${name}: ${t.cv.title}`}
        className={`mt-6 bg-white p-6 text-[13px] leading-relaxed shadow-[0_0_0_1px_#d1d5db] sm:p-10 print:mt-0 print:p-0 print:shadow-none ${INK}`}
      >
        <header className="mb-6">
          <h1 className="text-[28px] font-semibold leading-tight">{name}</h1>
          <p className={`mt-1 text-[14px] ${MUTED}`}>{headline}</p>
          {contacts.length > 0 && (
            <p className={`mt-3 flex flex-wrap gap-x-4 gap-y-1 font-mono text-[11.5px] ${MUTED}`}>
              {contacts.map((c, i) => (
                <span key={i}>{c}</span>
              ))}
            </p>
          )}
        </header>

        {bio && (
          <section aria-labelledby="cv-about" className="mb-6">
            <Heading id="cv-about">{t.cv.about}</Heading>
            <p>{bio}</p>
          </section>
        )}

        {WORK.length > 0 && (
          <section aria-labelledby="cv-experience" className="mb-6">
            <Heading id="cv-experience">{t.cv.experience}</Heading>
            <ul className="space-y-3">
              {WORK.map((e) => (
                <li key={e.organization} className="break-inside-avoid">
                  <div className="flex flex-wrap items-baseline justify-between gap-x-4">
                    <span>
                      <strong className="text-[14px] font-semibold">{e.organization}</strong>
                      {tr(e.title) && <span className={MUTED}> · {tr(e.title)}</span>}
                    </span>
                    <Period e={e} />
                  </div>
                  {tr(e.note) && <p>{tr(e.note)}</p>}
                  {e.projects.length > 0 && (
                    <p className={`font-mono text-[11px] ${MUTED}`}>
                      {t.cv.projects}: {e.projects.join(' · ')}
                    </p>
                  )}
                </li>
              ))}
            </ul>
          </section>
        )}

        {EDUCATION.length > 0 && (
          <section aria-labelledby="cv-education" className="mb-6">
            <Heading id="cv-education">{t.cv.education}</Heading>
            <ul className="space-y-3">
              {EDUCATION.map((e, i) => (
                <li key={`${e.organization}-${i}`} className="break-inside-avoid">
                  <div className="flex flex-wrap items-baseline justify-between gap-x-4">
                    <span>
                      <strong className="text-[14px] font-semibold">{tr(e.title)}</strong>
                      {e.organization && <span className={MUTED}> · {e.organization}</span>}
                    </span>
                    <Period e={e} />
                  </div>
                  {tr(e.note) && <p>{tr(e.note)}</p>}
                </li>
              ))}
            </ul>
          </section>
        )}

        <section aria-labelledby="cv-skills" className="mb-6">
          <Heading id="cv-skills">{t.cv.skills}</Heading>
          <dl className="space-y-1">
            {[
              [t.skills.groups.backend, backend],
              [t.skills.groups.frontend, frontend],
              [t.skills.categories.ai, aiSkills],
            ].map(([label, list]) => (
              <div key={label as string} className="grid grid-cols-[5.5rem_1fr] gap-3">
                <dt className={`font-mono text-[11px] uppercase tracking-wide ${MUTED}`}>{label as string}</dt>
                <dd>{(list as typeof backend).map((s) => tr(s.name)).join(' · ')}</dd>
              </div>
            ))}
          </dl>
        </section>

        <section aria-labelledby="cv-projects" className="mb-6">
          <Heading id="cv-projects">{t.cv.projects}</Heading>
          <ul className="space-y-3.5">
            {projectsSorted.map((p) => {
              const meta = [tr(p.role), p.year].filter(Boolean).join(' · ')
              const stack = p.skills.map((id) => skillById.get(id)).filter(Boolean).map((s) => tr(s!.name))
              return (
                <li key={p.slug} className="break-inside-avoid">
                  <div className="flex flex-wrap items-baseline justify-between gap-x-4">
                    <h3 className="text-[14px] font-semibold">{tr(p.title)}</h3>
                    {meta && <span className={`font-mono text-[11px] ${MUTED}`}>{meta}</span>}
                  </div>
                  {tr(p.summary) && <p>{tr(p.summary)}</p>}
                  <p className={`font-mono text-[11px] ${MUTED}`}>{stack.join(' · ')}</p>
                  {p.links.live && (
                    <p className="font-mono text-[11px]">
                      <a href={p.links.live} className={LINK}>
                        {p.links.live.replace(/^https?:\/\//, '').replace(/\/$/, '')}
                      </a>
                    </p>
                  )}
                </li>
              )
            })}
          </ul>
        </section>

        <p className={`font-mono text-[10.5px] ${MUTED}`}>
          {t.cv.updated}: {snapshot.generated_at}
        </p>
      </article>
    </div>
  )
}
