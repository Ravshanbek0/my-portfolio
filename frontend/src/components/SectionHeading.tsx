interface Props {
  index: number
  id?: string
  title: string
  intro?: string
  as?: 'h1' | 'h2'
}

/** Raqam sahifadagi haqiqiy tartibni bildiradi (ko'rinmaydigan bo'lim hisobga olinmaydi). */
export function SectionHeading({ index, id, title, intro, as: Tag = 'h2' }: Props) {
  return (
    <header className="mb-12 max-w-3xl">
      <p aria-hidden="true" className="mb-4 flex items-center gap-3 font-mono text-sm text-accent">
        {String(index).padStart(2, '0')}
        <span className="h-px w-10 bg-line-strong" />
      </p>
      <Tag id={id} className="text-3xl font-semibold tracking-tight md:text-5xl">
        {title}
      </Tag>
      {intro && <p className="mt-4 max-w-prose text-lg text-muted">{intro}</p>}
    </header>
  )
}
