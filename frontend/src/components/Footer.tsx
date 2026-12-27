import { Link } from 'react-router-dom'
import { useLang } from '../i18n/LangContext'
import { snapshot } from '../data'

export function Footer() {
  const { lang, t } = useLang()
  const { profile } = snapshot
  const linkCls = 'transition-colors hover:text-ink'
  return (
    <footer className="border-t border-line print:hidden">
      <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-x-6 gap-y-3 px-4 py-10 text-sm text-muted sm:px-6">
        <div className="flex flex-col gap-1">
          <span className="font-medium text-ink">{profile.full_name || t.brandFallback}</span>
          <span className="font-mono text-xs">
            {t.footer.updated}: {snapshot.generated_at}
          </span>
        </div>
        <nav aria-label={t.contact.direct} className="flex flex-wrap gap-x-6 gap-y-2">
          {profile.github_url && (
            <a href={profile.github_url} target="_blank" rel="noreferrer" className={linkCls}>
              GitHub
            </a>
          )}
          {profile.youtube_url && (
            <a href={profile.youtube_url} target="_blank" rel="noreferrer" className={linkCls}>
              YouTube
            </a>
          )}
          {profile.public_email && (
            <a href={`mailto:${profile.public_email}`} className={linkCls}>
              {t.contact.email}
            </a>
          )}
          <Link to={`/${lang}/cv`} className={linkCls}>
            {t.cv.link}
          </Link>
        </nav>
        <span className="font-mono text-xs">{t.footer.stack}</span>
      </div>
    </footer>
  )
}
