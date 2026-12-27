#!/usr/bin/env node
/**
 * Build vaqtida backend API'dan kontentni oladi va frontend uchun snapshot qiladi.
 * Brauzer kontent uchun API'ga bormaydi: sayt shu snapshot bilan ishlaydi, shuning uchun
 * API o'chiq bo'lsa ham ochiladi (faqat kontakt formasi API'ga murojaat qiladi).
 *
 * Ishlatish:
 *   node scripts/build-snapshot.mjs            (npm run build oldidan o'zi ishlaydi: "prebuild")
 *   node scripts/build-snapshot.mjs --save     (npm run snapshot: oxirgi yaxshi nusxani frontend/snapshot/ ga ham yozadi)
 *   --strict    fixture'ga tushishni taqiqlaydi (production uchun; SNAPSHOT_STRICT=1 ham bo'ladi)
 *   --api=URL   API manzili (aks holda SNAPSHOT_API_URL, keyin VITE_API_BASE_URL)
 *
 * Tartib (birinchisi ishlasa to'xtaydi):
 *   1. API              -> src/data/generated/snapshot.json (+ public/snapshot-media/ rasmlari)
 *   2. frontend/snapshot/ (commit qilingan oxirgi yaxshi nusxa)  [ogohlantirish bilan]
 *   3. src/data/snapshot.json (qo'lda yozilgan fixture)           [ogohlantirish bilan, --strict'da yo'q]
 *
 * Muhim farq: API ISHLAMASA (tarmoq, 5xx, 404) zaxiraga o'tiladi, lekin API javobi KONTRAKTGA
 * MOS KELMASA build YIQILADI: jimgina buzuq sayt chiqmaydi.
 */
import { promises as fs } from 'node:fs'
import path from 'node:path'
import { fileURLToPath, pathToFileURL } from 'node:url'
import { z } from 'zod'

/* ---------------------------------------------------------------------------------------------
 * Kontrakt: frontend/src/types.ts bilan bir xil shakl
 * ------------------------------------------------------------------------------------------- */

const l10n = z.object({ uz: z.string(), en: z.string() })
const yearMonth = z.string().regex(/^\d{4}-(0[1-9]|1[0-2])$/, 'YYYY-MM bo‘lishi kerak')

const profile = z.object({
  full_name: z.string(),
  headline: l10n,
  bio: l10n,
  location: l10n,
  public_email: z.string(),
  telegram_username: z.string(),
  github_url: z.string(),
  linkedin_url: z.string(),
  youtube_url: z.string(),
})

const experience = z.object({
  kind: z.enum(['work', 'education']),
  organization: z.string(),
  title: l10n,
  note: l10n,
  projects: z.array(z.string()),
  start: yearMonth.nullable(),
  end: yearMonth.nullable(),
  order: z.number().int(),
})

const skill = z.object({
  id: z.string().min(1),
  name: l10n,
  note: l10n,
  category: z.enum(['backend', 'database', 'devops', 'frontend', 'ai', 'other']),
  order: z.number().int(),
})

const projectImage = z.object({
  url: z.string().min(1),
  width: z.number().int().nonnegative(),
  height: z.number().int().nonnegative(),
  alt: l10n,
  is_cover: z.boolean(),
})

const diagramNode = z.object({
  id: z.string().min(1),
  label: l10n,
  kind: z.enum(['client', 'api', 'service', 'db', 'external', 'worker']),
  x: z.number().int().min(0),
  y: z.number().int().min(0),
})

const diagramEdge = z.object({
  from: z.string().min(1),
  to: z.string().min(1),
  label: l10n.nullish().transform((v) => v ?? undefined),
  bidirectional: z.boolean().optional(),
})

const caseStudy = z
  .object({
    reviewed: z.boolean(),
    architecture: z.object({ nodes: z.array(diagramNode), edges: z.array(diagramEdge) }),
    data_flow: z.object({ uz: z.array(z.string()), en: z.array(z.string()) }),
    challenge: l10n,
    solution: l10n,
  })
  .superRefine((cs, ctx) => {
    const ids = new Set(cs.architecture.nodes.map((n) => n.id))
    if (ids.size !== cs.architecture.nodes.length) {
      ctx.addIssue({ code: 'custom', message: 'diagramma tugun id\'lari takrorlanmasligi kerak', path: ['architecture', 'nodes'] })
    }
    cs.architecture.edges.forEach((e, i) => {
      for (const end of ['from', 'to']) {
        if (!ids.has(e[end])) {
          ctx.addIssue({ code: 'custom', message: `chiziq mavjud bo'lmagan tugunga ulangan: ${e[end]}`, path: ['architecture', 'edges', i, end] })
        }
      }
    })
  })

const project = z.object({
  slug: z.string().regex(/^[A-Za-z0-9_-]+$/, 'slug faqat harf, raqam, - va _ bo‘lishi kerak'),
  title: l10n,
  summary: l10n,
  /** Batafsil tushuntirish (oddiy markdown: `## sarlavha`, `- ro'yxat`, `kod`). Bo'sh = sahifa yo'q. */
  description: l10n,
  role: l10n,
  year: z.number().int().nullable(),
  status: z.enum(['live', 'in_development', 'archived']).nullable(),
  is_main: z.boolean(),
  order: z.number().int(),
  skills: z.array(z.string()),
  links: z.object({ live: z.string().nullable(), source: z.string().nullable(), docs: z.string().nullable() }),
  images: z.array(projectImage).optional(),
  case_study: caseStudy.nullable(),
})

export const snapshotSchema = z
  .object({
    generated_at: z.string().min(1),
    source: z.enum(['fixture', 'api', 'cache']),
    profile,
    experience: z.array(experience),
    skills: z.array(skill),
    projects: z.array(project),
  })
  .superRefine((s, ctx) => {
    const skillIds = new Set()
    s.skills.forEach((k, i) => {
      if (skillIds.has(k.id)) ctx.addIssue({ code: 'custom', message: `takroriy skill id: ${k.id}`, path: ['skills', i, 'id'] })
      skillIds.add(k.id)
    })
    const slugs = new Set()
    s.projects.forEach((p, i) => {
      if (slugs.has(p.slug)) ctx.addIssue({ code: 'custom', message: `takroriy slug: ${p.slug}`, path: ['projects', i, 'slug'] })
      slugs.add(p.slug)
      p.skills.forEach((id, j) => {
        if (!skillIds.has(id)) {
          ctx.addIssue({ code: 'custom', message: `noma'lum skill: ${id}`, path: ['projects', i, 'skills', j] })
        }
      })
    })
  })

/* ---------------------------------------------------------------------------------------------
 * Xatolar: ikki xil muomala
 * ------------------------------------------------------------------------------------------- */

/** API'ga yetib bo'lmadi yoki u ishlamayapti: zaxiraga o'tiladi. */
export class ApiUnavailableError extends Error {}
/** API javob berdi, lekin kontraktga mos emas: build yiqiladi. */
export class ShapeError extends Error {}

export function parseSnapshot(data, label) {
  const result = snapshotSchema.safeParse(data)
  if (result.success) return result.data
  const issues = result.error.issues
    .slice(0, 8)
    .map((i) => `${i.path.join('.') || '(ildiz)'}: ${i.message}`)
    .join('; ')
  const more = result.error.issues.length > 8 ? ` (+${result.error.issues.length - 8} ta xato)` : ''
  throw new ShapeError(`${label} kontraktga mos emas: ${issues}${more}`)
}

/* ---------------------------------------------------------------------------------------------
 * HTTP
 * ------------------------------------------------------------------------------------------- */

const MAX_JSON_BYTES = 5 * 1024 * 1024
const MAX_IMAGE_BYTES = 8 * 1024 * 1024
const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms))

function describe(err) {
  const code = err?.cause?.code ?? err?.code
  return [err?.name, code, err?.message].filter(Boolean).join(' ')
}

async function request(url, { fetchImpl, retries, timeoutMs, retryDelayMs, maxBytes, accept }) {
  let last
  for (let attempt = 0; attempt <= retries; attempt++) {
    if (attempt > 0 && retryDelayMs > 0) await sleep(retryDelayMs * attempt)
    try {
      const res = await fetchImpl(url, { headers: { Accept: accept }, signal: AbortSignal.timeout(timeoutMs) })
      if (res.status === 408 || res.status === 429 || res.status >= 500) {
        last = new Error(`HTTP ${res.status}`)
        await res.body?.cancel()
        continue
      }
      if (!res.ok) {
        await res.body?.cancel()
        throw new ApiUnavailableError(`${url}: HTTP ${res.status}`)
      }
      const declared = Number(res.headers.get('content-length') ?? 0)
      if (declared > maxBytes) throw new ShapeError(`${url}: javob juda katta (${declared} bayt)`)
      const buf = Buffer.from(await res.arrayBuffer())
      if (buf.length > maxBytes) throw new ShapeError(`${url}: javob juda katta (${buf.length} bayt)`)
      return buf
    } catch (err) {
      if (err instanceof ApiUnavailableError || err instanceof ShapeError) throw err
      last = err
    }
  }
  throw new ApiUnavailableError(`${url}: ${describe(last)}`)
}

async function getJson(apiBase, pathname, net) {
  const url = `${apiBase}${pathname}`
  const buf = await request(url, { ...net, maxBytes: MAX_JSON_BYTES, accept: 'application/json' })
  try {
    return JSON.parse(buf.toString('utf8'))
  } catch {
    throw new ApiUnavailableError(`${url}: javob JSON emas`)
  }
}

async function mapPool(items, limit, fn) {
  const out = new Array(items.length)
  let next = 0
  const worker = async () => {
    for (;;) {
      const i = next++
      if (i >= items.length) return
      out[i] = await fn(items[i], i)
    }
  }
  await Promise.all(Array.from({ length: Math.min(limit, items.length) }, worker))
  return out
}

/* ---------------------------------------------------------------------------------------------
 * Rasmlar
 * ------------------------------------------------------------------------------------------- */

export const MEDIA_PREFIX = '/snapshot-media/'
const SAFE_IMAGE_NAME = /^[A-Za-z0-9][A-Za-z0-9._-]{0,120}\.(jpe?g|png|webp)$/i

function sniffImage(buf) {
  if (buf.length > 12 && buf[0] === 0xff && buf[1] === 0xd8 && buf[2] === 0xff) return 'jpeg'
  if (buf.length > 12 && buf.subarray(0, 8).equals(Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]))) return 'png'
  if (buf.length > 12 && buf.subarray(0, 4).toString('latin1') === 'RIFF' && buf.subarray(8, 12).toString('latin1') === 'WEBP') return 'webp'
  return null
}

function* imagesOf(snapshot) {
  for (const p of snapshot.projects) for (const img of p.images ?? []) yield img
}

/** API bergan rasm URL'idan xavfsiz fayl nomi va yo'lni oladi (host e'tiborga olinmaydi, SSRF yo'q). */
function imageRef(url, apiBase) {
  let parsed
  try {
    parsed = new URL(url, apiBase)
  } catch {
    throw new ShapeError(`rasm URL'i yaroqsiz: ${url}`)
  }
  let name
  try {
    name = decodeURIComponent(parsed.pathname.split('/').pop() ?? '')
  } catch {
    throw new ShapeError(`rasm nomi yaroqsiz: ${url}`)
  }
  if (!SAFE_IMAGE_NAME.test(name)) throw new ShapeError(`rasm fayl nomi xavfsiz emas yoki kengaytmasi ruxsat etilmagan: ${name}`)
  return { name, pathname: parsed.pathname }
}

async function downloadImages(snapshot, apiBase, net, log) {
  const origin = new URL(apiBase).origin
  const media = new Map()
  const wanted = new Map()
  for (const img of imagesOf(snapshot)) {
    const ref = imageRef(img.url, apiBase)
    wanted.set(ref.name, ref.pathname)
    img.url = `${MEDIA_PREFIX}${ref.name}`
  }
  await mapPool([...wanted], 4, async ([name, pathname]) => {
    const buf = await request(`${origin}${pathname}`, { ...net, maxBytes: MAX_IMAGE_BYTES, accept: 'image/*' })
    const kind = sniffImage(buf)
    const ext = name.split('.').pop().toLowerCase().replace('jpg', 'jpeg')
    if (!kind || kind !== ext) throw new ShapeError(`${name}: fayl rasm emas yoki kengaytmasiga mos emas`)
    media.set(name, buf)
  })
  log.log(`[snapshot] ${media.size} ta rasm yuklab olindi`)
  return media
}

/* ---------------------------------------------------------------------------------------------
 * API -> snapshot
 * ------------------------------------------------------------------------------------------- */

export async function buildFromApi(apiBase, net, log = console) {
  const get = (p) => getJson(apiBase, p, net)
  const [profileRaw, experienceRaw, skillsRaw, list] = await Promise.all([
    get('/api/v1/profile/'),
    get('/api/v1/experience/'),
    get('/api/v1/skills/'),
    get('/api/v1/projects/'),
  ])
  if (!Array.isArray(list) || list.some((p) => typeof p?.slug !== 'string')) {
    throw new ShapeError('/api/v1/projects/ slug\'lar ro\'yxati bo\'lishi kerak')
  }
  const details = await mapPool(list, 4, (p) => get(`/api/v1/projects/${encodeURIComponent(p.slug)}/`))

  const snapshot = parseSnapshot(
    {
      generated_at: new Date().toISOString().slice(0, 10),
      source: 'api',
      profile: profileRaw,
      experience: experienceRaw,
      skills: skillsRaw,
      projects: details,
    },
    'API javobi',
  )
  const media = await downloadImages(snapshot, apiBase, net, log)
  return { snapshot, media }
}

/* ---------------------------------------------------------------------------------------------
 * Fayllar
 * ------------------------------------------------------------------------------------------- */

const layout = (root) => ({
  generated: path.join(root, 'src', 'data', 'generated', 'snapshot.json'),
  publicMedia: path.join(root, 'public', 'snapshot-media'),
  committed: path.join(root, 'snapshot', 'snapshot.json'),
  committedMedia: path.join(root, 'snapshot', 'media'),
})

async function writeJson(file, data) {
  await fs.mkdir(path.dirname(file), { recursive: true })
  const tmp = `${file}.tmp`
  await fs.writeFile(tmp, `${JSON.stringify(data, null, 2)}\n`)
  await fs.rename(tmp, file)
}

async function replaceDir(dir, files) {
  await fs.rm(dir, { recursive: true, force: true })
  await fs.mkdir(dir, { recursive: true })
  for (const [name, buf] of files) await fs.writeFile(path.join(dir, name), buf)
}

async function writeGenerated(root, snapshot, media) {
  const p = layout(root)
  await replaceDir(p.publicMedia, media)
  await writeJson(p.generated, snapshot)
}

async function writeCommitted(root, snapshot, media) {
  const p = layout(root)
  await replaceDir(p.committedMedia, media)
  await writeJson(p.committed, snapshot)
}

async function clearGenerated(root) {
  const p = layout(root)
  await fs.rm(p.generated, { force: true })
  await fs.rm(p.publicMedia, { recursive: true, force: true })
}

/** Commit qilingan oxirgi yaxshi nusxa; yo'q bo'lsa null. Buzuq bo'lsa ShapeError. */
export async function loadCommitted(root) {
  const p = layout(root)
  let text
  try {
    text = await fs.readFile(p.committed, 'utf8')
  } catch (err) {
    if (err.code === 'ENOENT') return null
    throw err
  }
  let data
  try {
    data = JSON.parse(text)
  } catch {
    throw new ShapeError('snapshot/snapshot.json yaroqsiz JSON')
  }
  const snapshot = parseSnapshot(data, 'snapshot/snapshot.json')
  const media = new Map()
  for (const img of imagesOf(snapshot)) {
    if (!img.url.startsWith(MEDIA_PREFIX)) throw new ShapeError(`snapshot/snapshot.json: rasm URL'i ${MEDIA_PREFIX} bilan boshlanishi kerak: ${img.url}`)
    const name = img.url.slice(MEDIA_PREFIX.length)
    if (!SAFE_IMAGE_NAME.test(name)) throw new ShapeError(`snapshot/snapshot.json: xavfsiz bo'lmagan rasm nomi: ${name}`)
    try {
      media.set(name, await fs.readFile(path.join(p.committedMedia, name)))
    } catch {
      throw new ShapeError(`snapshot/media/${name} topilmadi (snapshot.json unga havola qiladi)`)
    }
  }
  return { snapshot: { ...snapshot, source: 'cache' }, media }
}

/* ---------------------------------------------------------------------------------------------
 * Sozlama va asosiy oqim
 * ------------------------------------------------------------------------------------------- */

async function readDotenv(root) {
  const out = {}
  for (const name of ['.env', '.env.local']) {
    let text
    try {
      text = await fs.readFile(path.join(root, name), 'utf8')
    } catch {
      continue
    }
    for (const line of text.split(/\r?\n/)) {
      if (line.trimStart().startsWith('#')) continue
      const m = /^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*?)\s*$/.exec(line)
      if (!m) continue
      out[m[1]] = /^(['"]).*\1$/.test(m[2]) ? m[2].slice(1, -1) : m[2]
    }
  }
  return out
}

function parseArgs(argv) {
  const opts = { save: false, strict: false, api: '' }
  for (const arg of argv) {
    if (arg === '--save') opts.save = true
    else if (arg === '--strict') opts.strict = true
    else if (arg.startsWith('--api=')) opts.api = arg.slice('--api='.length)
    else throw new Error(`Noma'lum argument: ${arg}`)
  }
  return opts
}

function normalizeApiBase(raw) {
  let url
  try {
    url = new URL(raw)
  } catch {
    throw new ShapeError(`API manzili yaroqsiz: ${raw}`)
  }
  if (url.protocol !== 'http:' && url.protocol !== 'https:') throw new ShapeError(`API manzili http(s) bo'lishi kerak: ${raw}`)
  return `${url.origin}${url.pathname.replace(/\/+$/, '')}`
}

const intFrom = (value, fallback) => (value !== undefined && value !== '' && Number.isFinite(Number(value)) ? Number(value) : fallback)

export async function main({ root, env = process.env, argv = process.argv.slice(2), log = console, fetchImpl = fetch } = {}) {
  let opts
  try {
    opts = parseArgs(argv)
  } catch (err) {
    log.error(`[snapshot] ${err.message}`)
    return 2
  }

  const merged = { ...(await readDotenv(root)), ...env }
  const strict = opts.strict || merged.SNAPSHOT_STRICT === '1'
  const rawBase = opts.api || merged.SNAPSHOT_API_URL || merged.VITE_API_BASE_URL || ''
  const net = {
    fetchImpl,
    retries: intFrom(merged.SNAPSHOT_RETRIES, 2),
    timeoutMs: intFrom(merged.SNAPSHOT_TIMEOUT_MS, 10_000),
    retryDelayMs: intFrom(merged.SNAPSHOT_RETRY_DELAY_MS, 800),
  }

  let reason = ''
  if (!rawBase) {
    reason = "API manzili berilmagan (SNAPSHOT_API_URL yoki VITE_API_BASE_URL)"
  } else {
    try {
      const apiBase = normalizeApiBase(rawBase)
      log.log(`[snapshot] API: ${apiBase}`)
      const { snapshot, media } = await buildFromApi(apiBase, net, log)
      await writeGenerated(root, snapshot, media)
      if (opts.save) await writeCommitted(root, snapshot, media)
      log.log(
        `[snapshot] Tayyor: ${snapshot.projects.length} loyiha, ${snapshot.skills.length} ko'nikma, ${snapshot.experience.length} tajriba, ${media.size} rasm` +
          (opts.save ? ' (frontend/snapshot/ ga ham saqlandi: uni commit qiling)' : ''),
      )
      return 0
    } catch (err) {
      if (err instanceof ApiUnavailableError) reason = err.message
      else if (err instanceof ShapeError) {
        log.error(`[snapshot] XATO: ${err.message}`)
        log.error("[snapshot] Build to'xtatildi: buzuq ma'lumot bilan sayt chiqarilmaydi.")
        return 1
      } else throw err
    }
  }

  // --- zaxira ---
  if (opts.save) {
    log.error(`[snapshot] XATO: saqlash uchun API kerak. ${reason}`)
    return 1
  }
  log.warn(`[snapshot] OGOHLANTIRISH: API'dan olib bo'lmadi. ${reason}`)

  try {
    const cached = await loadCommitted(root)
    if (cached) {
      await writeGenerated(root, cached.snapshot, cached.media)
      log.warn(`[snapshot] OGOHLANTIRISH: commit qilingan oxirgi nusxa ishlatildi (frontend/snapshot/, ${cached.snapshot.generated_at}).`)
      return 0
    }
  } catch (err) {
    if (err instanceof ShapeError) {
      log.error(`[snapshot] XATO: ${err.message}`)
      return 1
    }
    throw err
  }

  if (strict) {
    log.error("[snapshot] XATO: API ishlamayapti va frontend/snapshot/ da zaxira nusxa yo'q (--strict: fixture ishlatilmaydi).")
    return 1
  }
  await clearGenerated(root)
  log.warn("[snapshot] OGOHLANTIRISH: zaxira nusxa ham yo'q. Build qo'lda yozilgan FIXTURE (src/data/snapshot.json) bilan chiqadi.")
  log.warn("[snapshot] Productionga chiqarishdan oldin API'ni ishga tushirib `npm run snapshot` qiling.")
  return 0
}

const isCli = process.argv[1] && import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href
if (isCli) {
  const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..')
  main({ root }).then(
    (code) => {
      process.exitCode = code
    },
    (err) => {
      console.error('[snapshot] Kutilmagan xato:', err)
      process.exitCode = 1
    },
  )
}
