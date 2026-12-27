// Ishga tushirish: npm test   (Node'ning o'rnatilgan test runner'i, qo'shimcha kutubxona yo'q)
import assert from 'node:assert/strict'
import { promises as fs } from 'node:fs'
import http from 'node:http'
import os from 'node:os'
import path from 'node:path'
import { afterEach, beforeEach, describe, it } from 'node:test'
import { fileURLToPath } from 'node:url'
import { main, snapshotSchema } from './build-snapshot.mjs'

const here = path.dirname(fileURLToPath(import.meta.url))
const fixture = JSON.parse(await fs.readFile(path.join(here, '..', 'src', 'data', 'snapshot.json'), 'utf8'))

const PNG = Buffer.from(
  'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==',
  'base64',
)
const IMG = 'a1b2c3d4e5f60718293a4b5c6d7e8f90.png'

/** Haqiqiy fixture'dan backend javoblariga o'xshash payload yig'adi. */
function payloads(base, { image = true } = {}) {
  const projects = structuredClone(fixture.projects).map((p) => ({ ...p, images: [] }))
  if (image) {
    projects[0].images = [
      { url: `${base}/media/projects/${IMG}`, width: 1, height: 1, alt: { uz: 'rasm', en: 'shot' }, is_cover: true },
    ]
  }
  return {
    profile: { ...fixture.profile, avatar: null, resume: { uz: null, en: null } },
    experience: structuredClone(fixture.experience),
    skills: structuredClone(fixture.skills),
    projects,
  }
}

/**
 * Soxta backend. `build(base)` payload qaytaradi (rasm URL'lari uchun port kerak).
 * `fail[pathname]` = shu yo'l uchun ketma-ket qaytariladigan status kodlari.
 */
async function startApi(build, { fail = {}, media = new Map([[IMG, PNG]]) } = {}) {
  let data
  const hits = []
  const failures = new Map(Object.entries(fail).map(([k, v]) => [k, [...v]]))
  const server = http.createServer((req, res) => {
    const { pathname } = new URL(req.url, 'http://x')
    hits.push(pathname)
    const queued = failures.get(pathname)
    if (queued?.length) {
      res.writeHead(queued.shift())
      return res.end('nope')
    }
    const send = (body, type = 'application/json') => {
      res.writeHead(200, { 'Content-Type': type })
      res.end(Buffer.isBuffer(body) || typeof body === 'string' ? body : JSON.stringify(body))
    }
    const notFound = () => {
      res.writeHead(404)
      res.end()
    }
    if (pathname === '/api/v1/profile/') return send(data.profile)
    if (pathname === '/api/v1/experience/') return send(data.experience)
    if (pathname === '/api/v1/skills/') return send(data.skills)
    if (pathname === '/api/v1/projects/') {
      return send(data.projects.map(({ case_study: _c, description: _d, ...rest }) => rest))
    }
    const detail = /^\/api\/v1\/projects\/([^/]+)\/$/.exec(pathname)
    if (detail) {
      const p = data.projects.find((x) => x.slug === detail[1])
      return p ? send(p) : notFound()
    }
    const file = /^\/media\/projects\/(.+)$/.exec(pathname)
    if (file && media.has(file[1])) return send(media.get(file[1]), 'image/png')
    return notFound()
  })
  await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve))
  const base = `http://127.0.0.1:${server.address().port}`
  data = build(base)
  return { base, data, hits, close: () => new Promise((resolve) => server.close(resolve)) }
}

async function deadUrl() {
  const server = http.createServer()
  await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve))
  const { port } = server.address()
  await new Promise((resolve) => server.close(resolve))
  return `http://127.0.0.1:${port}`
}

const FAST = { SNAPSHOT_RETRIES: '2', SNAPSHOT_RETRY_DELAY_MS: '0', SNAPSHOT_TIMEOUT_MS: '3000' }

let root
const servers = []

const exists = (p) =>
  fs.access(path.join(root, p)).then(
    () => true,
    () => false,
  )
const readJson = async (p) => JSON.parse(await fs.readFile(path.join(root, p), 'utf8'))

async function run(env, argv = []) {
  const lines = { log: [], warn: [], error: [] }
  const log = {
    log: (m) => lines.log.push(String(m)),
    warn: (m) => lines.warn.push(String(m)),
    error: (m) => lines.error.push(String(m)),
  }
  const code = await main({ root, env: { ...FAST, ...env }, argv, log })
  return { code, ...lines, all: [...lines.log, ...lines.warn, ...lines.error].join('\n') }
}

async function api(build = (base) => payloads(base), options) {
  const server = await startApi(build, options)
  servers.push(server)
  return server
}

/** API'dan `--save` bilan oxirgi yaxshi nusxani yozib, so'ng serverni o'chiradi. */
async function seedCommitted() {
  const server = await api()
  const result = await run({ SNAPSHOT_API_URL: server.base }, ['--save'])
  assert.equal(result.code, 0, result.all)
  await server.close()
  servers.splice(servers.indexOf(server), 1)
}

beforeEach(async () => {
  root = await fs.mkdtemp(path.join(os.tmpdir(), 'snapshot-test-'))
})
afterEach(async () => {
  await Promise.all(servers.splice(0).map((s) => s.close()))
  await fs.rm(root, { recursive: true, force: true })
})

describe('kontrakt', () => {
  it("qo'lda yozilgan fixture sxemaga mos", () => {
    snapshotSchema.parse(fixture)
  })

  it("noto'g'ri ma'lumotni rad etadi", () => {
    const badStatus = structuredClone(fixture)
    badStatus.projects[0].status = 'weird'
    assert.equal(snapshotSchema.safeParse(badStatus).success, false)

    const unknownSkill = structuredClone(fixture)
    unknownSkill.projects[0].skills = ['ghost']
    assert.equal(snapshotSchema.safeParse(unknownSkill).success, false)

    const badDate = structuredClone(fixture)
    badDate.experience[0].start = '2026-13'
    assert.equal(snapshotSchema.safeParse(badDate).success, false)
  })
})

describe('API ishlaganda', () => {
  it("snapshot yozadi, ortiqcha maydonlarni olib tashlaydi, rasmni yuklab URL'ni qayta yozadi", async () => {
    const server = await api()
    const result = await run({ SNAPSHOT_API_URL: server.base })
    assert.equal(result.code, 0, result.all)

    const snap = await readJson('src/data/generated/snapshot.json')
    assert.equal(snap.source, 'api')
    assert.match(snap.generated_at, /^\d{4}-\d{2}-\d{2}$/)
    assert.equal(snap.projects.length, fixture.projects.length)
    assert.equal(snap.skills.length, fixture.skills.length)
    assert.ok(!('avatar' in snap.profile) && !('resume' in snap.profile), 'profil faqat frontend maydonlari')
    assert.ok(snap.projects.every((p) => 'description' in p), 'description snapshot\'ga tushadi')
    assert.deepEqual(
      snap.projects.map((p) => p.description),
      fixture.projects.map((p) => p.description),
    )
    assert.equal(snap.projects[0].images[0].url, `/snapshot-media/${IMG}`)

    const saved = await fs.readFile(path.join(root, 'public', 'snapshot-media', IMG))
    assert.ok(saved.equals(PNG))
    assert.equal(await exists('snapshot/snapshot.json'), false, '--save bo\'lmasa commit nusxasiga tegmaydi')
    assert.deepEqual(result.warn, [])
  })

  it("har bir loyiha detail'i olinadi", async () => {
    const server = await api()
    await run({ SNAPSHOT_API_URL: server.base })
    for (const p of fixture.projects) assert.ok(server.hits.includes(`/api/v1/projects/${p.slug}/`), p.slug)
  })

  it('--save oxirgi yaxshi nusxani rasmlari bilan snapshot/ ga ham yozadi', async () => {
    const server = await api()
    const result = await run({ SNAPSHOT_API_URL: server.base }, ['--save'])
    assert.equal(result.code, 0, result.all)
    assert.equal((await readJson('snapshot/snapshot.json')).source, 'api')
    assert.ok((await fs.readFile(path.join(root, 'snapshot', 'media', IMG))).equals(PNG))
  })

  it('vaqtinchalik 5xx xatolarda qayta urinadi', async () => {
    const server = await api(undefined, { fail: { '/api/v1/profile/': [503, 503] } })
    const result = await run({ SNAPSHOT_API_URL: server.base })
    assert.equal(result.code, 0, result.all)
    assert.equal(server.hits.filter((h) => h === '/api/v1/profile/').length, 3)
  })

  it("API manzili .env.local dan ham o'qiladi", async () => {
    const server = await api()
    await fs.writeFile(path.join(root, '.env.local'), `# izoh\nVITE_API_BASE_URL="${server.base}/"\n`)
    const result = await run({})
    assert.equal(result.code, 0, result.all)
    assert.equal((await readJson('src/data/generated/snapshot.json')).source, 'api')
  })
})

describe("API o'chiq bo'lganda zaxira", () => {
  it("commit qilingan oxirgi nusxaga o'tadi (source=cache, rasmlari bilan)", async () => {
    await seedCommitted()
    const committed = await readJson('snapshot/snapshot.json')

    const result = await run({ SNAPSHOT_API_URL: await deadUrl() })
    assert.equal(result.code, 0, result.all)
    assert.match(result.warn.join('\n'), /oxirgi nusxa/)

    const snap = await readJson('src/data/generated/snapshot.json')
    assert.equal(snap.source, 'cache')
    assert.equal(snap.generated_at, committed.generated_at)
    assert.deepEqual(snap.projects, committed.projects)
    assert.ok((await fs.readFile(path.join(root, 'public', 'snapshot-media', IMG))).equals(PNG))
  })

  it('--strict bilan ham commit nusxasi ishlaydi', async () => {
    await seedCommitted()
    const result = await run({ SNAPSHOT_API_URL: await deadUrl() }, ['--strict'])
    assert.equal(result.code, 0, result.all)
  })

  it("nusxa ham yo'q bo'lsa fixture ishlatiladi (eski generated fayllar tozalanadi) va ogohlantiradi", async () => {
    await fs.mkdir(path.join(root, 'src', 'data', 'generated'), { recursive: true })
    await fs.writeFile(path.join(root, 'src', 'data', 'generated', 'snapshot.json'), '{"eski":true}')
    await fs.mkdir(path.join(root, 'public', 'snapshot-media'), { recursive: true })
    await fs.writeFile(path.join(root, 'public', 'snapshot-media', 'eski.png'), 'x')

    const result = await run({ SNAPSHOT_API_URL: await deadUrl() })
    assert.equal(result.code, 0, result.all)
    assert.match(result.warn.join('\n'), /FIXTURE/)
    assert.equal(await exists('src/data/generated/snapshot.json'), false)
    assert.equal(await exists('public/snapshot-media'), false)
  })

  it("--strict: nusxa ham yo'q bo'lsa fixture'ga tushmaydi, build yiqiladi", async () => {
    const result = await run({ SNAPSHOT_API_URL: await deadUrl() }, ['--strict'])
    assert.equal(result.code, 1)
    assert.match(result.error.join('\n'), /fixture ishlatilmaydi/)
  })

  it('SNAPSHOT_STRICT=1 ham --strict bilan bir xil', async () => {
    const result = await run({ SNAPSHOT_API_URL: await deadUrl(), SNAPSHOT_STRICT: '1' })
    assert.equal(result.code, 1)
  })

  it("404 (masalan profil yaratilmagan) zaxiraga o'tadi, qayta urinmaydi", async () => {
    const server = await api(undefined, { fail: { '/api/v1/profile/': [404] } })
    const result = await run({ SNAPSHOT_API_URL: server.base })
    assert.equal(result.code, 0, result.all)
    assert.equal(server.hits.filter((h) => h === '/api/v1/profile/').length, 1)
    assert.match(result.warn.join('\n'), /FIXTURE/)
  })

  it("doimiy 500 (bitta loyiha detail'i) butun snapshot'ni yarim qoldirmaydi: zaxiraga o'tadi", async () => {
    const slug = fixture.projects[2].slug
    const server = await api(undefined, { fail: { [`/api/v1/projects/${slug}/`]: [500, 500, 500, 500] } })
    const result = await run({ SNAPSHOT_API_URL: server.base })
    assert.equal(result.code, 0, result.all)
    assert.equal(await exists('src/data/generated/snapshot.json'), false)
  })

  it("API manzili berilmagan bo'lsa zaxiraga o'tadi", async () => {
    const result = await run({})
    assert.equal(result.code, 0, result.all)
    assert.match(result.warn.join('\n'), /berilmagan/)
  })

  it("--save uchun API shart: ishlamasa xato va hech narsa yozilmaydi", async () => {
    const result = await run({ SNAPSHOT_API_URL: await deadUrl() }, ['--save'])
    assert.equal(result.code, 1)
    assert.equal(await exists('snapshot/snapshot.json'), false)
  })
})

describe("kontrakt buzilganda build yiqiladi (zaxiraga o'tmaydi)", () => {
  async function expectShapeFailure(build, pattern, options) {
    await seedCommitted() // zaxira bor, lekin buzuq javobni yashirmasligi kerak
    const before = await readJson('src/data/generated/snapshot.json')
    const server = await api(build, options)
    const result = await run({ SNAPSHOT_API_URL: server.base })
    assert.equal(result.code, 1, result.all)
    assert.match(result.error.join('\n'), pattern)
    assert.deepEqual(await readJson('src/data/generated/snapshot.json'), before, 'buzuq javob mavjud snapshot\'ni o\'zgartirmaydi')
  }

  it("noma'lum status", async () => {
    await expectShapeFailure((base) => {
      const d = payloads(base)
      d.projects[1].status = 'weird'
      return d
    }, /status/)
  })

  it("loyiha noma'lum skill'ga havola qiladi", async () => {
    await expectShapeFailure((base) => {
      const d = payloads(base)
      d.projects[0].skills = ['ghost']
      return d
    }, /noma'lum skill: ghost/)
  })

  it('diagramma chizig\'i mavjud bo\'lmagan tugunga ulangan', async () => {
    await expectShapeFailure((base) => {
      const d = payloads(base)
      d.projects.find((p) => p.case_study).case_study.architecture.edges.push({ from: 'client', to: 'nope' })
      return d
    }, /mavjud bo'lmagan tugun/)
  })

  it('rasm fayli aslida rasm emas', async () => {
    await expectShapeFailure((base) => payloads(base), /rasm emas/, { media: new Map([[IMG, Buffer.from('<html>hi</html>')]]) })
  })

  it("rasm nomida yo'l o'zgartirish urinishi (../)", async () => {
    await expectShapeFailure((base) => {
      const d = payloads(base)
      d.projects[0].images[0].url = `${base}/media/projects/..%2F..%2Fevil.png`
      return d
    }, /xavfsiz emas/)
  })

  it("ruxsat etilmagan rasm turi (SVG)", async () => {
    await expectShapeFailure((base) => {
      const d = payloads(base)
      d.projects[0].images[0].url = `${base}/media/projects/logo.svg`
      return d
    }, /xavfsiz emas/)
  })
})

describe('commit qilingan nusxa buzilgan bo\'lsa', () => {
  it("yaroqsiz JSON: API yo'q bo'lsa jimgina o'tmaydi, build yiqiladi", async () => {
    await fs.mkdir(path.join(root, 'snapshot'), { recursive: true })
    await fs.writeFile(path.join(root, 'snapshot', 'snapshot.json'), '{ buzuq')
    const result = await run({ SNAPSHOT_API_URL: await deadUrl() })
    assert.equal(result.code, 1)
    assert.match(result.error.join('\n'), /yaroqsiz JSON/)
  })

  it("snapshot.json havola qilgan rasm snapshot/media da yo'q", async () => {
    await seedCommitted()
    await fs.rm(path.join(root, 'snapshot', 'media', IMG))
    const result = await run({ SNAPSHOT_API_URL: await deadUrl() })
    assert.equal(result.code, 1)
    assert.match(result.error.join('\n'), /topilmadi/)
  })
})

describe('sozlama xatolari', () => {
  it('API manzili http(s) bo\'lmasa xato', async () => {
    const result = await run({ SNAPSHOT_API_URL: 'ftp://example.com' })
    assert.equal(result.code, 1)
    assert.match(result.error.join('\n'), /http\(s\)/)
  })

  it("noma'lum argument", async () => {
    const result = await run({}, ['--nope'])
    assert.equal(result.code, 2)
  })
})
