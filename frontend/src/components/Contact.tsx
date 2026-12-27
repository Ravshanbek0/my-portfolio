import { useRef, useState, type FormEvent } from 'react'
import { Link } from 'react-router-dom'
import { useLang } from '../i18n/LangContext'
import { API_BASE } from '../lib/env'
import { snapshot } from '../data'
import { SectionHeading } from './SectionHeading'

type Field = 'name' | 'email' | 'message'
type Status = 'idle' | 'sending' | 'success' | 'throttled' | 'unavailable' | 'notConfigured' | 'invalid'

const LIMITS: Record<Field, [number, number]> = {
  name: [2, 100],
  email: [5, 254],
  message: [10, 2000],
}
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/

const inputCls =
  'block w-full rounded-xl border border-field bg-bg px-4 py-3 text-base text-ink placeholder:text-muted focus:border-accent aria-[invalid=true]:border-warn'

const labelCls = 'mb-2 block text-sm font-medium'

const rowCls =
  'group flex items-center justify-between gap-4 rounded-2xl border border-line bg-surface-2/50 px-4 py-3.5 transition-colors hover:border-accent'

interface Row {
  label: string
  value: string
  text: string
  href: string
  external: boolean
}

/** To'g'ridan-to'g'ri aloqa: berilmagan qiymat dev'da yorliq bilan, production'da umuman ko'rinmaydi. */
function DirectLinks() {
  const { lang, t } = useLang()
  const { profile } = snapshot
  const tg = profile.telegram_username.replace(/^@/, '')

  const rows: Row[] = [
    {
      label: t.contact.email,
      value: profile.public_email,
      text: profile.public_email,
      href: `mailto:${profile.public_email}`,
      external: false,
    },
    {
      label: 'GitHub',
      value: profile.github_url,
      text: profile.github_url.replace(/^https?:\/\//, ''),
      href: profile.github_url,
      external: true,
    },
    {
      label: 'LinkedIn',
      value: profile.linkedin_url,
      text: profile.linkedin_url.replace(/^https?:\/\/(www\.)?/, ''),
      href: profile.linkedin_url,
      external: true,
    },
    {
      label: 'YouTube',
      value: profile.youtube_url,
      text: profile.youtube_url.replace(/^https?:\/\/(www\.)?/, '').replace(/\/$/, ''),
      href: profile.youtube_url,
      external: true,
    },
    {
      label: t.contact.telegramLabel,
      value: tg,
      text: `@${tg}`,
      href: `https://t.me/${tg}`,
      external: true,
    },
  ]
  const visible = rows.filter((r) => r.value)

  return (
    <ul aria-label={t.contact.direct} className="flex flex-col gap-3">
      {visible.map((r) => (
        <li key={r.label}>
          {r.value ? (
            <a
              href={r.href}
              {...(r.external ? { target: '_blank', rel: 'noreferrer' } : {})}
              className={rowCls}
            >
              <span className="min-w-0">
                <span className="block font-mono text-xs uppercase tracking-widest text-muted">{r.label}</span>
                <span className="block truncate font-medium">{r.text}</span>
              </span>
              <span aria-hidden="true" className="text-muted transition-colors group-hover:text-accent">
                {r.external ? '↗' : '→'}
              </span>
            </a>
          ) : null}
        </li>
      ))}
      <li>
        <Link to={`/${lang}/cv`} className={rowCls}>
          <span className="min-w-0">
            <span className="block font-mono text-xs uppercase tracking-widest text-muted">{t.cv.link}</span>
            <span className="block truncate font-medium">{t.about.cvLink}</span>
          </span>
          <span aria-hidden="true" className="text-muted transition-colors group-hover:text-accent">
            →
          </span>
        </Link>
      </li>
    </ul>
  )
}

/** API'ga yetib bo'lmaganda: xabar yo'qolmasin deb, to'g'ridan-to'g'ri kanallarni shu yerning o'zida ko'rsatadi. */
function FallbackChannels() {
  const { profile } = snapshot
  const tg = profile.telegram_username.replace(/^@/, '')
  const links = [
    profile.public_email && { href: `mailto:${profile.public_email}`, text: profile.public_email, external: false },
    tg && { href: `https://t.me/${tg}`, text: `Telegram @${tg}`, external: true },
  ].filter((l): l is { href: string; text: string; external: boolean } => !!l)
  if (!links.length) return null
  return (
    <p className="mt-2 flex flex-wrap gap-x-5 gap-y-1">
      {links.map((l) => (
        <a
          key={l.href}
          href={l.href}
          {...(l.external ? { target: '_blank', rel: 'noreferrer' } : {})}
          className="font-medium text-ink underline underline-offset-4 hover:text-accent"
        >
          {l.text}
        </a>
      ))}
    </p>
  )
}

const REQUEST_TIMEOUT_MS = 12_000

export function Contact({ index }: { index: number }) {
  const { lang, t } = useLang()
  const [values, setValues] = useState({ name: '', email: '', message: '', website: '' })
  const [errors, setErrors] = useState<Partial<Record<Field, string>>>({})
  const [status, setStatus] = useState<Status>('idle')
  const refs = {
    name: useRef<HTMLInputElement>(null),
    email: useRef<HTMLInputElement>(null),
    message: useRef<HTMLTextAreaElement>(null),
  }

  function validate(): Partial<Record<Field, string>> {
    const out: Partial<Record<Field, string>> = {}
    ;(Object.keys(LIMITS) as Field[]).forEach((f) => {
      const v = values[f].trim()
      const [min, max] = LIMITS[f]
      if (!v) out[f] = t.contact.errors.required
      else if (v.length < min) out[f] = t.contact.errors.too_short
      else if (v.length > max) out[f] = t.contact.errors.too_long
      else if (f === 'email' && !EMAIL_RE.test(v)) out[f] = t.contact.errors.invalid
    })
    return out
  }

  async function onSubmit(e: FormEvent) {
    e.preventDefault()
    if (status === 'sending') return
    const errs = validate()
    setErrors(errs)
    const first = (Object.keys(errs) as Field[])[0]
    if (first) {
      refs[first].current?.focus()
      return
    }
    if (!API_BASE) {
      setStatus('notConfigured')
      return
    }
    setStatus('sending')
    // Server javob bermasa forma "yuborilmoqda"da qotib qolmasin.
    const controller = new AbortController()
    const timer = window.setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS)
    try {
      const res = await fetch(`${API_BASE}/api/v1/contact/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        signal: controller.signal,
        body: JSON.stringify({
          name: values.name.trim(),
          email: values.email.trim(),
          message: values.message.trim(),
          locale: lang,
          website: values.website,
        }),
      })
      if (res.ok) {
        setStatus('success')
        setValues({ name: '', email: '', message: '', website: '' })
      } else if (res.status === 429) setStatus('throttled')
      else if (res.status === 400) setStatus('invalid')
      else setStatus('unavailable')
    } catch {
      setStatus('unavailable')
    } finally {
      window.clearTimeout(timer)
    }
  }

  function set(f: keyof typeof values, v: string) {
    setValues((s) => ({ ...s, [f]: v }))
    if (f !== 'website' && errors[f as Field]) setErrors((s) => ({ ...s, [f]: undefined }))
  }

  const statusText: Record<Exclude<Status, 'idle' | 'sending'>, string> = {
    success: t.contact.success,
    throttled: t.contact.throttled,
    unavailable: t.contact.unavailable,
    notConfigured: t.contact.notConfigured,
    invalid: t.contact.errors.invalid,
  }

  function fieldProps(f: Field) {
    return {
      id: `contact-${f}`,
      name: f,
      value: values[f],
      onChange: (e: { target: { value: string } }) => set(f, e.target.value),
      'aria-invalid': errors[f] ? (true as const) : undefined,
      'aria-describedby': errors[f] ? `contact-${f}-err` : undefined,
      className: inputCls,
    }
  }

  return (
    <section id="contact">
      <div className="mx-auto max-w-6xl px-4 pb-20 pt-16 sm:px-6 md:pb-28 md:pt-24">
        <div
          className="card p-6 sm:p-10 md:p-14"
          style={{ backgroundImage: 'radial-gradient(60% 70% at 0% 0%, var(--glow), transparent)' }}
        >
          <div className="grid items-start gap-12 lg:grid-cols-[minmax(0,5fr)_minmax(0,7fr)] lg:gap-16">
            <div>
              <SectionHeading index={index} title={t.contact.title} intro={t.contact.intro} />
              <DirectLinks />
            </div>

            <form onSubmit={onSubmit} noValidate className="relative rounded-2xl border border-line bg-bg/70 p-5 md:p-8">
              <div className="grid gap-5 sm:grid-cols-2">
                <div>
                  <label htmlFor="contact-name" className={labelCls}>
                    {t.contact.name}
                  </label>
                  <input {...fieldProps('name')} ref={refs.name} type="text" autoComplete="name" maxLength={100} />
                  {errors.name && (
                    <p id="contact-name-err" className="mt-1.5 text-sm text-warn">
                      {errors.name}
                    </p>
                  )}
                </div>
                <div>
                  <label htmlFor="contact-email" className={labelCls}>
                    {t.contact.email}
                  </label>
                  <input {...fieldProps('email')} ref={refs.email} type="email" autoComplete="email" maxLength={254} />
                  {errors.email && (
                    <p id="contact-email-err" className="mt-1.5 text-sm text-warn">
                      {errors.email}
                    </p>
                  )}
                </div>
              </div>

              <div className="mt-5">
                <label htmlFor="contact-message" className={labelCls}>
                  {t.contact.message}
                </label>
                <textarea {...fieldProps('message')} ref={refs.message} rows={6} maxLength={2000} />
                {errors.message && (
                  <p id="contact-message-err" className="mt-1.5 text-sm text-warn">
                    {errors.message}
                  </p>
                )}
              </div>

              {/* Honeypot: odam ko'rmaydi va Tab bilan kirmaydi; bot to'ldirsa server xabarni saqlamaydi. */}
              <div aria-hidden="true" className="absolute -left-[9999px] h-0 w-0 overflow-hidden">
                <label htmlFor="contact-website">{t.contact.honeypot}</label>
                <input
                  id="contact-website"
                  name="website"
                  type="text"
                  tabIndex={-1}
                  autoComplete="off"
                  value={values.website}
                  onChange={(e) => set('website', e.target.value)}
                />
              </div>

              <div className="mt-6 flex flex-wrap items-center gap-4">
                <button type="submit" disabled={status === 'sending'} className="btn btn-primary">
                  {status === 'sending' ? t.contact.sending : t.contact.send}
                </button>
              </div>

              <div role="status" aria-live="polite" className="mt-5 min-h-6 text-sm">
                {status !== 'idle' && status !== 'sending' && (
                  <p className={status === 'success' ? 'text-ink' : 'text-warn'}>{statusText[status]}</p>
                )}
                {status === 'unavailable' && <FallbackChannels />}
              </div>
            </form>
          </div>
        </div>
      </div>
    </section>
  )
}
