import { createContext, useContext, useMemo, type ReactNode } from 'react'
import type { L10n, Lang } from '../types'
import { en, uz, type Dict } from './ui'

interface LangValue {
  lang: Lang
  t: Dict
  /** Ikki tilli maydondan joriy tilni tanlaydi (bo'sh bo'lsa ikkinchi tilga qaytadi). */
  tr: (value: L10n) => string
}

const Ctx = createContext<LangValue | null>(null)

export const LANGS: readonly Lang[] = ['uz', 'en']

export function isLang(value: string | undefined): value is Lang {
  return value === 'uz' || value === 'en'
}

export function defaultLang(): Lang {
  try {
    const saved = localStorage.getItem('lang')
    if (isLang(saved ?? undefined)) return saved as Lang
  } catch {
    /* ignore */
  }
  return navigator.language.toLowerCase().startsWith('en') ? 'en' : 'uz'
}

export function LangProvider({ lang, children }: { lang: Lang; children: ReactNode }) {
  const value = useMemo<LangValue>(
    () => ({
      lang,
      t: lang === 'uz' ? uz : en,
      tr: (v) => v[lang] || v[lang === 'uz' ? 'en' : 'uz'] || '',
    }),
    [lang],
  )
  return <Ctx.Provider value={value}>{children}</Ctx.Provider>
}

export function useLang(): LangValue {
  const v = useContext(Ctx)
  if (!v) throw new Error('useLang LangProvider ichida ishlatilishi kerak')
  return v
}

/** `/uz/projects/x` → `/en/projects/x` */
export function swapLangPath(pathname: string, next: Lang): string {
  const parts = pathname.split('/').filter(Boolean)
  if (parts.length && isLang(parts[0])) parts[0] = next
  else parts.unshift(next)
  return '/' + parts.join('/')
}
