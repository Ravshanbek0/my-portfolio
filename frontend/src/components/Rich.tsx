import { Fragment } from 'react'

/** Matndagi `kod` bo'laklarini <code> qiladi. Boshqa HTML qabul qilinmaydi (XSS yo'q). */
export function Rich({ text }: { text: string }) {
  const parts = text.split('`')
  return (
    <>
      {parts.map((part, i) =>
        i % 2 === 1 ? (
          <code
            key={i}
            className="rounded-sm bg-accent-soft px-1.5 py-0.5 font-mono text-[0.88em] text-ink"
          >
            {part}
          </code>
        ) : (
          <Fragment key={i}>{part}</Fragment>
        ),
      )}
    </>
  )
}
