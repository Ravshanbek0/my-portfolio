import { useLang } from '../i18n/LangContext'
import { aboutVisible, snapshot } from '../data'
import { useMeta } from '../lib/useMeta'
import { Hero } from '../components/Hero'
import { Projects } from '../components/Projects'
import { Skills } from '../components/Skills'
import { About } from '../components/About'
import { HowBuilt } from '../components/HowBuilt'
import { Contact } from '../components/Contact'

export function Home() {
  const { t, tr } = useLang()
  const headline = tr(snapshot.profile.headline)
  useMeta(`${snapshot.profile.full_name || t.brandFallback} | ${headline}`, headline)

  // Raqamlar sahifadagi haqiqiy tartibni bildiradi: ko'rinmaydigan bo'lim raqam yemaydi.
  let n = 0
  const next = () => ++n

  return (
    <>
      <Hero />
      <Projects index={next()} />
      <Skills index={next()} />
      {aboutVisible && <About index={next()} />}
      <HowBuilt index={next()} />
      <Contact index={next()} />
    </>
  )
}
