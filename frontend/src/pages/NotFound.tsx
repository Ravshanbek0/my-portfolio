import { Link } from 'react-router-dom'
import { useLang } from '../i18n/LangContext'
import { useMeta } from '../lib/useMeta'

export function NotFound() {
  const { lang, t } = useLang()
  useMeta(t.notFound.title)
  return (
    <section className="mx-auto max-w-6xl px-4 py-28 sm:px-6">
      <p className="font-mono text-sm text-accent">404</p>
      <h1 className="mt-4 text-5xl font-semibold tracking-tight md:text-7xl">{t.notFound.title}</h1>
      <Link to={`/${lang}`} className="btn btn-primary mt-10">
        <span aria-hidden="true">←</span>
        {t.notFound.back}
      </Link>
    </section>
  )
}
