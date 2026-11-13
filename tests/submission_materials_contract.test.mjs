import assert from 'node:assert/strict'
import fs from 'node:fs'
import path from 'node:path'
import test from 'node:test'

const ROOT = path.resolve(import.meta.dirname, '..')
const EXPECTED_NAME = '星地智调：AI+6G健康感知通信调度'
const LEGACY_PUBLIC_TITLES = [
  '星地智调：面向6G星地融合的健康感知智能通信调度',
  '星地智调——面向6G星地融合的健康感知智能通信调度',
]

function read(relativePath) {
  return fs.readFileSync(path.join(ROOT, relativePath), 'utf8')
}

function walkTextFiles(relativeDir, suffixes) {
  const root = path.join(ROOT, relativeDir)
  const files = []
  const visit = (dir) => {
    for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
      const full = path.join(dir, entry.name)
      if (entry.isDirectory()) visit(full)
      else if (suffixes.some((suffix) => entry.name.endsWith(suffix))) files.push(full)
    }
  }
  visit(root)
  return files
}

test('public identity freezes a work name within the 20-character submission limit', () => {
  const identity = JSON.parse(read('configs/public_identity.json'))
  assert.equal(identity.work_name, EXPECTED_NAME)
  assert.ok([...identity.work_name].length <= 20)
})

test('current public-facing report, deck story, readme and frontend use the frozen short name', () => {
  const publicFiles = [
    path.join(ROOT, 'README.md'),
    path.join(ROOT, 'docs/report/report_v3.md'),
    path.join(ROOT, 'scripts/presentation_story_v2.mjs'),
    ...walkTextFiles('frontend/src', ['.ts', '.tsx']),
  ]
  const combined = publicFiles.map((file) => fs.readFileSync(file, 'utf8')).join('\n')
  assert.match(combined, new RegExp(EXPECTED_NAME.replace(/[+]/g, '\\+')))
  for (const legacyTitle of LEGACY_PUBLIC_TITLES) {
    assert.equal(combined.includes(legacyTitle), false, `legacy public title remains: ${legacyTitle}`)
  }
})
