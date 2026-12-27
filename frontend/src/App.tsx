import { useEffect } from 'react'
import { Navigate, Outlet, Route, Routes, useLocation, useParams } from 'react-router-dom'
import { LangProvider, defaultLang, isLang, useLang } from './i18n/LangContext'
import { Header } from './components/Header'
import { Footer } from './components/Footer'
import { Home } from './pages/Home'
import { ProjectPage } from './pages/ProjectPage'
import { Cv } from './pages/Cv'
import { NotFound } from './pages/NotFound'

/** Sahifa almashganda tepaga, `#bo'lim` bo'lsa o'sha bo'limga o'tkazadi. */
function ScrollManager() {
  const { pathname, hash } = useLocation()
  useEffect(() => {
    if (hash) {
      const el = document.getElementById(hash.slice(1))
      if (el) {
        el.scrollIntoView()
        return
      }
    }
    window.scrollTo(0, 0)
  }, [pathname, hash])
  return null
}

function Shell() {
  const { lang, t } = useLang()
  useEffect(() => {
    document.documentElement.lang = lang
  }, [lang])

  return (
    <>
      <a
        href="#main"
        className="absolute left-3 top-3 z-50 -translate-y-20 rounded-full border border-accent bg-surface px-5 py-2.5 text-sm font-medium focus:translate-y-0 print:hidden"
      >
        {t.skip}
      </a>
      <Header />
      <main id="main">
        <Outlet />
      </main>
      <Footer />
      <ScrollManager />
    </>
  )
}

function LangRoute() {
  const { lang } = useParams()
  if (!isLang(lang)) return <NotFoundShell />
  return (
    <LangProvider lang={lang}>
      <Shell />
    </LangProvider>
  )
}

/** Noma'lum til prefiksi: uz tilida 404 ko'rsatamiz. */
function NotFoundShell() {
  return (
    <LangProvider lang="uz">
      <Shell404 />
    </LangProvider>
  )
}

function Shell404() {
  return (
    <>
      <Header />
      <main id="main">
        <NotFound />
      </main>
      <Footer />
    </>
  )
}

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Navigate to={`/${defaultLang()}`} replace />} />
      <Route path="/:lang" element={<LangRoute />}>
        <Route index element={<Home />} />
        <Route path="projects/:slug" element={<ProjectPage />} />
        <Route path="cv" element={<Cv />} />
        <Route path="*" element={<NotFound />} />
      </Route>
    </Routes>
  )
}
