import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'

import type { AssistantApi, AssistantAnswer, KnowledgeOverview } from '../api/assistant'
import { AssistantPage } from './AssistantPage'

const KNOWLEDGE: KnowledgeOverview = {
  status: {
    mode: 'model_api', provider_configured: true, model: 'deepseek-chat', database: 'sqlite',
    retrieval: 'SQLite FTS5 + BM25', last_indexed_at: '2026-11-12T08:00:00+08:00',
    collection_count: 3, document_count: 18, chunk_count: 74,
  },
  collections: [
    { name: '运行证据', documents: 8, chunks: 32 },
    { name: '系统说明', documents: 10, chunks: 42 },
  ],
  recent_retrievals: [],
}

const ANSWER: AssistantAnswer = {
  mode: 'model_api', answer: '当前调度依据健康状态、链路质量与任务时限共同形成。',
  model: 'deepseek-chat', run_id: null,
  citations: [{ chunk_id: 17, collection: '运行证据', title: '调度决策说明',
    source_path: 'docs/evidence/decision.md', excerpt: '调度评分综合健康风险、链路可靠性和任务截止时间。', score: 0.91 }],
  retrieval: [], retrieval_ms: 12.4, generation_ms: 364.2, degraded_reason: null,
}

function api(answer: AssistantAnswer = ANSWER): AssistantApi {
  return {
    getStatus: vi.fn().mockResolvedValue(KNOWLEDGE.status),
    getKnowledge: vi.fn().mockResolvedValue(KNOWLEDGE),
    chat: vi.fn().mockResolvedValue(answer),
  }
}

describe('evidence-grounded assistant page', () => {
  it('shows the real knowledge base and returns a cited model answer', async () => {
    const user = userEvent.setup()
    const client = api()
    render(<AssistantPage api={client} />)

    expect(await screen.findByText('SQLite 知识库')).toBeInTheDocument()
    expect(screen.getByText('18')).toBeInTheDocument()
    expect(screen.getByText('74')).toBeInTheDocument()
    expect(screen.getByText('运行证据')).toBeInTheDocument()

    await user.type(screen.getByRole('textbox', { name: '向智能研判助手提问' }), '为什么选择当前链路？')
    await user.click(screen.getByRole('button', { name: '发送问题' }))

    expect(await screen.findByText(ANSWER.answer)).toBeInTheDocument()
    expect(screen.getByText('docs/evidence/decision.md')).toBeInTheDocument()
    expect(screen.getAllByText(/在线模型 · deepseek-chat/).length).toBeGreaterThan(0)
    expect(client.chat).toHaveBeenCalledWith('为什么选择当前链路？', null)
  })

  it('makes local-evidence degradation and evidence refusal explicit', async () => {
    const user = userEvent.setup()
    const local = api({ ...ANSWER, mode: 'local_evidence', model: null, degraded_reason: 'MODEL_API_NOT_CONFIGURED' })
    const { unmount } = render(<AssistantPage api={local} />)

    await user.type(screen.getByRole('textbox', { name: '向智能研判助手提问' }), '说明当前证据')
    await user.click(screen.getByRole('button', { name: '发送问题' }))
    expect((await screen.findAllByText(/本地证据回答/)).length).toBeGreaterThan(0)
    expect(screen.getByText(/模型服务未参与本次生成/)).toBeInTheDocument()

    unmount()
    const refused = api({ ...ANSWER, mode: 'refused', answer: '当前知识库没有检索到足以支持该问题的证据，因此不生成确定性结论。', model: null, citations: [], degraded_reason: 'NO_RETRIEVED_EVIDENCE' })
    render(<AssistantPage api={refused} />)
    await user.type(screen.getByRole('textbox', { name: '向智能研判助手提问' }), '给出不存在的结果')
    await user.click(screen.getByRole('button', { name: '发送问题' }))
    expect(await screen.findByText(/不生成确定性结论/)).toBeInTheDocument()
    expect(screen.getAllByText(/证据不足，已拒绝生成/).length).toBeGreaterThan(0)
  })

  it('shows a bounded service error without inventing an answer', async () => {
    const user = userEvent.setup()
    const failing = api()
    vi.mocked(failing.chat).mockRejectedValue(new Error('network down'))
    render(<AssistantPage api={failing} />)

    await user.type(screen.getByRole('textbox', { name: '向智能研判助手提问' }), '当前状态？')
    await user.click(screen.getByRole('button', { name: '发送问题' }))

    await waitFor(() => expect(screen.getByRole('alert')).toHaveTextContent(/暂时无法连接智能研判服务/))
    expect(screen.queryByText(ANSWER.answer)).not.toBeInTheDocument()
  })
})
