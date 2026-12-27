// Shakllar tasdiqlangan API sxemasiga mos (docs/phase-1-design.md, 5-bo'lim).
// Snapshot (build vaqtida API'dan olinadigan JSON) aynan shu shaklda bo'ladi.

export type Lang = 'uz' | 'en'
export type L10n = Record<Lang, string>

export type SkillCategory = 'backend' | 'database' | 'devops' | 'frontend' | 'ai' | 'other'
export type ProjectStatus = 'live' | 'in_development' | 'archived'
export type NodeKind = 'client' | 'api' | 'service' | 'db' | 'external' | 'worker'

export interface Profile {
  full_name: string
  headline: L10n
  bio: L10n
  /** Ikki tilli: "Fargʻona" / "Fergana". */
  location: L10n
  public_email: string
  telegram_username: string
  github_url: string
  linkedin_url: string
  youtube_url: string
}

export interface Skill {
  id: string
  name: L10n
  note: L10n
  category: SkillCategory
  order: number
}

export interface DiagramNode {
  id: string
  label: L10n
  kind: NodeKind
  /** Mantiqiy to'r ustuni va qatori (piksel emas). */
  x: number
  y: number
}

export interface DiagramEdge {
  from: string
  to: string
  label?: L10n
  bidirectional?: boolean
}

export interface CaseStudy {
  /** false: egasi hali tasdiqlamagan qoralama. Production'da yashiriladi. */
  reviewed: boolean
  architecture: { nodes: DiagramNode[]; edges: DiagramEdge[] }
  data_flow: Record<Lang, string[]>
  challenge: L10n
  solution: L10n
}

/** Loyiha screenshoti (API shakli, docs/phase-1-design.md). Fixture'da bo'sh; fayl `src/assets/projects/<slug>.*` dan ham olinadi. */
export interface ProjectImage {
  url: string
  width: number
  height: number
  alt: L10n
  is_cover: boolean
}

export interface Project {
  slug: string
  title: L10n
  /** Bo'sh satr = tavsif hali berilmagan. */
  summary: L10n
  /** Batafsil tushuntirish: oddiy markdown (`## sarlavha`, `- ro'yxat`, `kod`). Bo'sh = batafsil sahifa yo'q. */
  description: L10n
  role: L10n
  year: number | null
  status: ProjectStatus | null
  is_main: boolean
  order: number
  /** Skill id'lari. */
  skills: string[]
  links: { live: string | null; source: string | null; docs: string | null }
  images?: ProjectImage[]
  case_study: CaseStudy | null
}

/**
 * CV vaqt chizig'i yozuvi: ish/amaliyot (`work`) yoki taʼlim (`education`).
 * Sanalar "YYYY-MM". `work` uchun `end: null` = hozirgacha; `education` uchun faqat `end` (tugatgan oy) ko'rsatiladi.
 * Bo'sh satr/null = ma'lumot berilmagan (production'da yashiriladi).
 */
export interface Experience {
  kind: 'work' | 'education'
  /** Kompaniya, jamoa yoki o'quv markaz. */
  organization: string
  /** Lavozim yoki kurs nomi. */
  title: L10n
  /** 1-2 gap: nima qilingan. */
  note: L10n
  /** Shu joyda qilingan loyihalar nomi (matn). */
  projects: string[]
  start: string | null
  end: string | null
  order: number
}

export interface Snapshot {
  /** "YYYY-MM-DD": ma'lumot API'dan olingan sana (zaxira nusxada: o'sha nusxa olingan sana). */
  generated_at: string
  /** `fixture`: qo'lda yozilgan; `api`: shu build'da API'dan; `cache`: API o'chiq edi, commit qilingan oxirgi nusxa. */
  source: 'fixture' | 'api' | 'cache'
  profile: Profile
  experience: Experience[]
  skills: Skill[]
  projects: Project[]
}
