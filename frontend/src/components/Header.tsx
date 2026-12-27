import { Link, useLocation } from 'react-router-dom'
import { LANGS, swapLangPath, useLang } from '../i18n/LangContext'
import { useTheme } from '../lib/theme'
import { aboutVisible, snapshot } from '../data'

function SunIcon() {
  return (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.75" aria-hidden="true">
      <circle cx="12" cy="12" r="4" />
      <path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4" />
    </svg>
  )
}

function MoonIcon() {
  return (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.75" aria-hidden="true">
      <path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z" />
    </svg>
  )
}

/** "Ravshanbek Nabijonov" → "RN" */
function initials(name: string): string {
  const parts = name.trim().split(/\s+/).filter(Boolean)
  return (parts[0]?.[0] ?? '') + (parts[1]?.[0] ?? '')
}

export function Header() {
  const { lang, t } = useLang()
  const { pathname, hash } = useLocation()
  const { theme, toggle } = useTheme()
  const name = snapshot.profile.full_name || t.brandFallback

  const links: Array<[string, string]> = [
    ['projects', t.nav.projects],
    ['skills', t.nav.skills],
    ...(aboutVisible ? ([['about', t.nav.about]] as Array<[string, string]>) : []),
    ['built', t.nav.built],
    ['contact', t.nav.contact],
  ]

  return (
    <header className="sticky top-3 z-40 px-3 print:hidden">
      <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-x-3 gap-y-1 rounded-3xl border border-line bg-bg/80 p-1.5 shadow-[0_10px_30px_-12px_rgba(0,0,0,0.4)] backdrop-blur-xl md:max-w-fit md:flex-nowrap md:rounded-full">
        <Link
          to={`/${lang}`}
          aria-label={name}
          className="flex items-center gap-2.5 rounded-full py-0.5 pl-0.5 pr-3 text-sm font-medium tracking-tight"
        >
          <span
            aria-hidden="true"
            className="grid h-9 w-9 place-items-center rounded-full bg-accent font-mono text-sm font-semibold uppercase text-accent-ink"
          >
            {initials(name) || '·'}
          </span>
          <span className="md:hidden lg:inline">{name}</span>
        </Link>

        <nav aria-label={t.controls.mainNav} className="order-last w-full overflow-x-auto md:order-none md:w-auto md:overflow-visible">
          <ul className="flex gap-0.5 whitespace-nowrap text-sm">
            {links.map(([id, label]) => (
              <li key={id}>
                <Link
                  to={`/${lang}#${id}`}
                  className="block rounded-full px-3.5 py-2.5 text-muted transition-colors hover:bg-surface-2 hover:text-ink"
                >
                  {label}
                </Link>
              </li>
            ))}
          </ul>
        </nav>

        <div className="flex items-center gap-1.5 pr-0.5">
          <div role="group" aria-label={t.controls.langLabel} className="flex rounded-full border border-line p-0.5 font-mono text-xs">
            {LANGS.map((l) => (
              <Link
                key={l}
                to={swapLangPath(pathname, l) + hash}
                lang={l}
                hrefLang={l}
                aria-current={l === lang ? 'true' : undefined}
                onClick={() => {
                  try {
                    localStorage.setItem('lang', l)
                  } catch {
                    /* ignore */
                  }
                }}
                className={`flex h-8 min-w-9 items-center justify-center rounded-full px-2 uppercase transition-colors ${
                  l === lang ? 'bg-accent text-accent-ink' : 'text-muted hover:text-ink'
                }`}
              >
                {l}
              </Link>
            ))}
          </div>
          <button
            type="button"
            onClick={toggle}
            aria-label={theme === 'dark' ? t.controls.toLight : t.controls.toDark}
            title={theme === 'dark' ? t.controls.toLight : t.controls.toDark}
            className="flex h-9 w-9 items-center justify-center rounded-full border border-line text-muted transition-colors hover:text-ink"
          >
            {theme === 'dark' ? <SunIcon /> : <MoonIcon />}
          </button>
        </div>
      </div>
    </header>
  )
}
