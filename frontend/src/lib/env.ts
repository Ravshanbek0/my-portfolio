export const API_BASE = (import.meta.env.VITE_API_BASE_URL ?? '').replace(/\/$/, '')
export const SOURCE_URL = import.meta.env.VITE_SOURCE_URL ?? ''

/** Faqat dev'da: API snapshot'i bo'lsa ham qo'lda yozilgan fixture'ni ishlatish. */
export const useFixture: boolean = import.meta.env.DEV && import.meta.env.VITE_USE_FIXTURE === '1'
