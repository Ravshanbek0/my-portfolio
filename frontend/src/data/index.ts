import fixture from './snapshot.json'
import type { Project, Snapshot } from '../types'
import { useFixture } from '../lib/env'

/**
 * Kontent manbai (birinchi mavjud bo'lgani):
 *   1. `generated/snapshot.json`: `scripts/build-snapshot.mjs` yozadi (build vaqtida API'dan,
 *      API o'chiq bo'lsa `frontend/snapshot/` dagi commit qilingan oxirgi nusxadan). Git'ga tushmaydi.
 *   2. `snapshot.json`: qo'lda yozilgan fixture (oxirgi zaxira; `source: "fixture"`).
 *
 * Brauzer kontent uchun API'ga bormaydi: hammasi build vaqtida shu faylga yozib qo'yiladi.
 */
const generated = import.meta.glob<Snapshot>('./generated/snapshot.json', { eager: true, import: 'default' })

export const snapshot: Snapshot = (!useFixture && Object.values(generated)[0]) || (fixture as unknown as Snapshot)

export const projectsSorted = [...snapshot.projects].sort((a, b) => a.order - b.order)
export const experienceSorted = [...snapshot.experience].sort((a, b) => a.order - b.order)
export const skillsSorted = [...snapshot.skills].sort((a, b) => a.order - b.order)
export const skillById = new Map(skillsSorted.map((s) => [s.id, s]))
/** Dasturlash texnologiyalari (loyihalardagi dalil chizig'i bilan) va AI/kontent vositalari alohida ko'rsatiladi. */
export const techSkills = skillsSorted.filter((s) => s.category !== 'ai')
export const aiSkills = skillsSorted.filter((s) => s.category === 'ai')

/**
 * Case study faqat asosiy (`is_main`) loyihada va egasi tasdiqlagan (`reviewed`) bo'lsa ochiladi.
 * Asosiy bo'lmagan loyihada ma'lumot saqlanib tursa ham ko'rsatilmaydi: kartada, hisoblagichda va sahifada bir xil qoida.
 */
export function hasCase(p: Project): boolean {
  return p.is_main && !!p.case_study && p.case_study.reviewed
}

/** Batafsil tushuntirish matni bor (uz yoki en to'ldirilgan). Eski generated nusxada maydon bo'lmasa ham yiqilmaydi. */
export function hasDetails(p: Project): boolean {
  return !!(p.description?.uz?.trim() || p.description?.en?.trim())
}

/** Rasm bosilganda ichki sahifa ochiladimi: asosiy loyihada case study, boshqasida tushuntirish sahifasi. */
export function hasPage(p: Project): boolean {
  return hasCase(p) || hasDetails(p)
}

export const aboutVisible = !!(snapshot.profile.bio.uz || snapshot.profile.bio.en)
