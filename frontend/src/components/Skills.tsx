import { useLang } from '../i18n/LangContext'
import { aiSkills, projectsSorted, snapshot, techSkills } from '../data'
import type { Skill } from '../types'
import { SectionHeading } from './SectionHeading'

const BACKEND_SIDE = new Set(['backend', 'database', 'devops'])

function SkillTile({ skill }: { skill: Skill }) {
  const { t, tr } = useLang()
  const total = projectsSorted.length
  const used = projectsSorted.filter((p) => p.skills.includes(skill.id))
  const note = tr(skill.note)

  return (
    <li className="flex flex-col gap-3 rounded-2xl border border-line bg-surface-2/50 p-4">
      <div>
        <p className="font-medium">{tr(skill.name)}</p>
        {note && <p className="mt-0.5 text-sm text-muted">{note}</p>}
      </div>
      <div className="mt-auto flex items-center gap-3">
        <div aria-hidden="true" className="flex flex-1 gap-1">
          {projectsSorted.map((p) => (
            <span
              key={p.slug}
              title={tr(p.title)}
              className={`h-1.5 flex-1 rounded-full ${p.skills.includes(skill.id) ? 'bg-accent' : 'bg-line-strong/60'}`}
            />
          ))}
        </div>
        <p className="shrink-0 font-mono text-xs tabular-nums text-muted">{t.skills.evidence(used.length, total)}</p>
      </div>
      <span className="sr-only">{used.map((p) => tr(p.title)).join(', ')}</span>
    </li>
  )
}

function Panel({ title, skills, className = '', listClass }: { title: string; skills: Skill[]; className?: string; listClass: string }) {
  return (
    <div className={`card p-6 md:p-8 ${className}`}>
      <h3 className="mb-6 flex items-center gap-2.5 font-mono text-xs uppercase tracking-widest text-muted">
        <span aria-hidden="true" className="h-2 w-2 rounded-full bg-accent" />
        {title}
      </h3>
      <ul className={`grid gap-3 ${listClass}`}>
        {skills.map((s) => (
          <SkillTile key={s.id} skill={s} />
        ))}
      </ul>
    </div>
  )
}

/** AI/kontent vositasi: loyihalardagi dalil chizig'i yo'q, faqat qaysi loyihada ishlatilgani (kodda ko'ringani) yoziladi. */
function AiTile({ skill }: { skill: Skill }) {
  const { t, tr } = useLang()
  const used = projectsSorted.filter((p) => p.skills.includes(skill.id))
  const note = tr(skill.note)

  return (
    <li className="flex flex-col gap-1 rounded-2xl border border-line bg-surface-2/50 p-4">
      <p className="font-medium">{tr(skill.name)}</p>
      {note && <p className="text-sm text-muted">{note}</p>}
      {used.length > 0 && (
        <p className="mt-auto pt-2 font-mono text-xs text-accent">
          {t.skills.usedIn}: {used.map((p) => tr(p.title)).join(', ')}
        </p>
      )}
    </li>
  )
}

function AiPanel() {
  const { t } = useLang()
  const youtube = snapshot.profile.youtube_url
  const handle = youtube.match(/@[\w.-]+/)?.[0] ?? 'YouTube'

  return (
    <div className="card p-6 md:p-8 lg:col-span-5">
      <h3 className="mb-2 flex items-center gap-2.5 font-mono text-xs uppercase tracking-widest text-muted">
        <span aria-hidden="true" className="h-2 w-2 rounded-full bg-accent" />
        {t.skills.groups.ai}
      </h3>
      <p className="mb-6 max-w-2xl text-sm text-muted">{t.skills.aiIntro}</p>
      <ul className="grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
        {aiSkills.map((s) => (
          <AiTile key={s.id} skill={s} />
        ))}
      </ul>
      {youtube && (
        <p className="mt-6 flex flex-wrap items-center gap-x-2 gap-y-1 border-t border-line pt-5 text-sm text-muted">
          {t.skills.youtubeLead}
          <a
            href={youtube}
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center gap-1 font-medium text-accent underline-offset-4 hover:underline"
          >
            {handle}
            <span aria-hidden="true">↗</span>
          </a>
        </p>
      )}
    </div>
  )
}

export function Skills({ index }: { index: number }) {
  const { t } = useLang()
  const backend = techSkills.filter((s) => BACKEND_SIDE.has(s.category))
  const frontend = techSkills.filter((s) => !BACKEND_SIDE.has(s.category))

  return (
    <section id="skills">
      <div className="mx-auto max-w-6xl px-4 py-16 sm:px-6 md:py-24">
        <SectionHeading index={index} title={t.skills.title} intro={t.skills.intro} />
        <div className="grid gap-5 lg:grid-cols-5">
          <Panel title={t.skills.groups.backend} skills={backend} className="lg:col-span-3" listClass="sm:grid-cols-2" />
          <Panel
            title={t.skills.groups.frontend}
            skills={frontend}
            className="lg:col-span-2"
            listClass="sm:grid-cols-2 lg:grid-cols-1"
          />
          {(aiSkills.length > 0 || snapshot.profile.youtube_url) && <AiPanel />}
        </div>
      </div>
    </section>
  )
}
