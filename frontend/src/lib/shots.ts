import type { L10n, Project } from '../types'

/**
 * Loyiha screenshotlari.
 *
 * 1) API/snapshot'dagi `project.images` (cover birinchi) — backend ulangach shu manba.
 * 2) Aks holda `src/assets/projects/<slug>.(png|jpg|jpeg|webp|avif)` fayli.
 *    Fayl nomi loyiha `slug`i bilan bir xil bo'lishi kerak; boshqa sozlama shart emas.
 */
export const SHOT_DIR = 'src/assets/projects'

const local = import.meta.glob('../assets/projects/*.{png,jpg,jpeg,webp,avif}', {
  eager: true,
  query: '?url',
  import: 'default',
}) as Record<string, string>

const bySlug = new Map<string, string>()
for (const [path, url] of Object.entries(local)) {
  const file = path.split('/').pop() ?? ''
  bySlug.set(file.replace(/\.[^.]+$/, ''), url)
}

export interface Cover {
  src: string
  alt: L10n | null
}

export function coverFor(project: Project): Cover | null {
  const images = project.images ?? []
  const api = images.find((i) => i.is_cover) ?? images[0]
  if (api) return { src: api.url, alt: api.alt }
  const src = bySlug.get(project.slug)
  return src ? { src, alt: null } : null
}
