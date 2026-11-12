import { describe, expect, it, vi } from 'vitest'

import { createAssistantApi } from './assistant'


function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } })
}


describe('assistant api client', () => {
  it('posts the question and optional run context to the server', async () => {
    const fetchFn = vi.fn().mockResolvedValue(jsonResponse({
      mode: 'model_api', answer: '有依据的回答', model: 'deepseek-chat', run_id: 'run-42',
      citations: [], retrieval: [], retrieval_ms: 8.2, generation_ms: 420, degraded_reason: null,
    }))
    const api = createAssistantApi({ baseUrl: 'http://x/', fetchFn })

    const answer = await api.chat('为什么选择保守下界？', 'run-42')

    expect(answer.mode).toBe('model_api')
    expect(fetchFn).toHaveBeenCalledWith('http://x/assistant/chat', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ question: '为什么选择保守下界？', run_id: 'run-42' }),
    })
  })

  it('reads knowledge status and surfaces transport errors', async () => {
    const fetchFn = vi.fn()
      .mockResolvedValueOnce(jsonResponse({ mode: 'local_evidence', provider_configured: false, model: null,
        database: 'sqlite', retrieval: 'fts5+lexical', last_indexed_at: '2026-11-12T00:00:00Z',
        collection_count: 4, document_count: 8, chunk_count: 42 }))
      .mockRejectedValueOnce(new TypeError('offline'))
    const api = createAssistantApi({ baseUrl: '', fetchFn })

    await expect(api.getStatus()).resolves.toMatchObject({ database: 'sqlite', chunk_count: 42 })
    await expect(api.getKnowledge()).rejects.toThrow(/未连接到智能研判服务/)
  })
})
