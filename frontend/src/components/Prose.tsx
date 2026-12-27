import { parseBlocks, toSections } from '../lib/prose'
import { Rich } from './Rich'

/** Loyiha tushuntirishini bo'limlarga bo'lib chiqaradi (chap: raqam va sarlavha, o'ng: matn). */
export function Prose({ text }: { text: string }) {
  const sections = toSections(parseBlocks(text))
  return (
    <div className="divide-y divide-line">
      {sections.map((section, i) => (
        <section
          key={i}
          aria-labelledby={section.title ? `about-${i}` : undefined}
          className="grid gap-4 py-8 first:pt-0 last:pb-0 md:grid-cols-[13rem_minmax(0,1fr)] md:gap-10"
        >
          <div>
            {section.title && (
              <>
                <p aria-hidden="true" className="mb-2 font-mono text-sm text-accent">
                  {String(i + 1).padStart(2, '0')}
                </p>
                <h2 id={`about-${i}`} className="text-xl font-semibold tracking-tight md:text-2xl">
                  {section.title}
                </h2>
              </>
            )}
          </div>
          <div className="flex max-w-prose flex-col gap-4 text-base leading-relaxed md:text-lg">
            {section.body.map((block, j) =>
              block.kind === 'list' ? (
                block.ordered ? (
                  <ol key={j} className="list-decimal space-y-2 pl-6 marker:font-mono marker:text-accent">
                    {block.items.map((item, k) => (
                      <li key={k}>
                        <Rich text={item} />
                      </li>
                    ))}
                  </ol>
                ) : (
                  <ul key={j} className="list-disc space-y-2 pl-6 marker:text-accent">
                    {block.items.map((item, k) => (
                      <li key={k}>
                        <Rich text={item} />
                      </li>
                    ))}
                  </ul>
                )
              ) : (
                <p key={j}>
                  <Rich text={block.text} />
                </p>
              ),
            )}
          </div>
        </section>
      ))}
    </div>
  )
}
