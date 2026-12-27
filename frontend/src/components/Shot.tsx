import { Link } from 'react-router-dom'
import { useLang } from '../i18n/LangContext'
import { hasPage } from '../data'
import type { Project } from '../types'
import { coverFor } from '../lib/shots'

function hostOf(url: string | null): string {
  if (!url) return ''
  try {
    return new URL(url).host
  } catch {
    return ''
  }
}

interface Props {
  project: Project
  /** Sahifaning birinchi ekranidagi rasm uchun true (lazy yuklanmaydi). */
  eager?: boolean
  className?: string
  /**
   * Rasm bosilganda: jonli sayt bo'lsa shu saytga (yangi oynada), bo'lmasa loyihaning ichki sahifasiga.
   * Foydalanuvchi allaqachon o'sha sahifada bo'lsa `false` (o'ziga havola qilmaslik uchun).
   */
  internal?: boolean
}

/**
 * Loyiha screenshoti brauzer oynasi ramkasida. 16:10 nisbat doim saqlanadi, shuning uchun
 * rasm yuklanguncha yoki bo'lmasa ham sahifa siljimaydi. Rasm tepasidan boshlab kesiladi.
 * Ota element `group` bo'lsa, hover'da rasm biroz kattalashadi.
 */
export function Shot({ project, eager = false, className = '', internal = true }: Props) {
  const { lang, t, tr } = useLang()
  const cover = coverFor(project)
  const title = tr(project.title)
  const label = hostOf(project.links.live) || project.slug
  const alt = (cover?.alt && tr(cover.alt)) || t.projects.shotAlt(title)
  const live = project.links.live
  const inner = !live && internal && hasPage(project)

  const frame = (
    <div
      className={`overflow-hidden rounded-xl border border-line-strong/60 bg-surface shadow-[0_24px_60px_-28px_rgba(0,0,0,0.55)] ${className}`}
    >
      <div aria-hidden="true" className="flex h-8 items-center gap-1.5 border-b border-line bg-surface-2 px-3">
        <span className="h-2.5 w-2.5 rounded-full bg-line-strong" />
        <span className="h-2.5 w-2.5 rounded-full bg-line-strong" />
        <span className="h-2.5 w-2.5 rounded-full bg-line-strong" />
        <span className="ml-2 truncate font-mono text-[11px] text-muted">{label}</span>
      </div>
      <div className="relative aspect-[16/10] overflow-hidden bg-surface-2">
        {cover ? (
          <img
            src={cover.src}
            alt={alt}
            width={1600}
            height={1000}
            loading={eager ? 'eager' : 'lazy'}
            decoding="async"
            className="absolute inset-0 h-full w-full object-cover object-top transition-transform duration-500 ease-out group-hover:scale-[1.03]"
          />
        ) : (
          <div aria-hidden="true" className="shot-empty absolute inset-0 grid place-items-center p-4 text-center">
            <span className="select-none font-mono text-lg text-muted/70">{title}</span>
          </div>
        )}
        {(live || inner) && (
          <span
            aria-hidden="true"
            className="pointer-events-none absolute bottom-3 right-3 inline-flex items-center gap-1.5 rounded-full border border-line-strong bg-surface/90 px-3 py-1.5 font-mono text-xs text-ink shadow-lg backdrop-blur transition-opacity duration-200 md:opacity-0 md:group-hover/shot:opacity-100 md:group-focus-visible/shot:opacity-100"
          >
            {live ? t.projects.hintSite : t.projects.hintDetails}
            <span>{live ? '↗' : '→'}</span>
          </span>
        )}
      </div>
    </div>
  )

  const linkClass = 'group/shot block rounded-xl'
  if (live) {
    return (
      <a
        href={live}
        target="_blank"
        rel="noreferrer noopener"
        aria-label={t.projects.openSite(title)}
        className={linkClass}
      >
        {frame}
      </a>
    )
  }
  if (inner) {
    return (
      <Link to={`/${lang}/projects/${project.slug}`} aria-label={t.projects.openDetails(title)} className={linkClass}>
        {frame}
      </Link>
    )
  }
  return frame
}
