import { FormEvent, useEffect, useMemo, useState } from 'react'

import { createAssistantApi, type AssistantAnswer, type AssistantApi, type KnowledgeOverview } from '../api/assistant'
import { useOptionalSharedRun } from '../state/RunContext'
import { DEFAULT_BASE_URL } from '../state/useRun'

const SUGGESTED_QUESTIONS = [
  '当前健康状态如何影响调度决策？',
  '为什么选择当前链路与发送时机？',
  '本次回答由哪些运行证据支持？',
]

function answerMode(answer: AssistantAnswer | null, knowledge: KnowledgeOverview | null) {
  if (answer?.mode === 'model_api') return `在线模型 · ${answer.model ?? '已连接'}`
  if (answer?.mode === 'local_evidence') return '本地证据回答'
  if (answer?.mode === 'refused') return '证据不足，已拒绝生成'
  if (knowledge?.status.provider_configured) return `在线模型 · ${knowledge.status.model ?? '已连接'}`
  return '本地证据模式'
}

export function AssistantPage({ api: injectedApi }: { api?: AssistantApi }) {
  const sharedRun = useOptionalSharedRun()
  const api = useMemo(() => injectedApi ?? createAssistantApi({ baseUrl: DEFAULT_BASE_URL }), [injectedApi])
  const runId = sharedRun?.state.kind === 'online' ? sharedRun.state.runId : null
  const [question, setQuestion] = useState('')
  const [lastQuestion, setLastQuestion] = useState<string | null>(null)
  const [answer, setAnswer] = useState<AssistantAnswer | null>(null)
  const [knowledge, setKnowledge] = useState<KnowledgeOverview | null>(null)
  const [loading, setLoading] = useState(false)
  const [serviceError, setServiceError] = useState<string | null>(null)

  useEffect(() => {
    let active = true
    api.getKnowledge()
      .then((value) => { if (active) setKnowledge(value) })
      .catch(() => undefined)
    return () => { active = false }
  }, [api])

  async function ask(value: string) {
    const trimmed = value.trim()
    if (!trimmed || loading) return
    setLastQuestion(trimmed)
    setAnswer(null)
    setServiceError(null)
    setLoading(true)
    try {
      setAnswer(await api.chat(trimmed, runId))
      api.getKnowledge().then(setKnowledge).catch(() => undefined)
    } catch {
      setServiceError('暂时无法连接智能研判服务，系统没有生成或补写任何回答。请检查服务状态后重试。')
    } finally {
      setLoading(false)
    }
  }

  function submitQuestion(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    void ask(question)
    setQuestion('')
  }

  function askSuggestedQuestion(value: string) {
    void ask(value)
  }

  const mode = answerMode(answer, knowledge)

  return (
    <section className="assistant-page">
      <header className="assistant-page__intro">
        <div>
          <p className="eyebrow">RAG DECISION COPILOT</p>
          <h1>智能研判</h1>
          <p>先检索运行证据，再调用模型生成解释；每条回答保留来源、检索得分和运行上下文。</p>
        </div>
        <div className="assistant-boundary">
          <span>当前服务</span>
          <strong>{mode}</strong>
          {runId ? <small><span>在线任务已连接</span><code>{runId}</code></small> : <small>未绑定运行 · 基于项目知识库检索</small>}
        </div>
      </header>

      <div className="assistant-layout">
        <div className="assistant-thread">
          {!lastQuestion && (
            <div className="assistant-empty">
              <span aria-hidden="true">⌁</span>
              <h2>从真实运行数据与项目资料中检索</h2>
              <p>可询问健康预测、链路选择、发送时机、调度依据和证据来源。没有足够证据时，系统会明确拒绝生成结论。</p>
            </div>
          )}
          {lastQuestion && (
            <div className="assistant-message assistant-message--user">
              <span>研判问题</span>
              <p>{lastQuestion}</p>
            </div>
          )}
          {loading && <div className="assistant-processing" role="status"><i /><span>正在检索证据并生成回答…</span></div>}
          {serviceError && <div className="assistant-service-error" role="alert">{serviceError}</div>}
          {answer && (
            <article className={`assistant-message assistant-message--answer assistant-message--${answer.mode}`}>
              <div className="assistant-message__meta">
                <span className="assistant-avatar" aria-hidden="true">✦</span>
                <span>
                  <strong>星地智能研判助手</strong>
                  <small>{mode}</small>
                </span>
                <span className="assistant-latency">检索 {answer.retrieval_ms.toFixed(0)} ms · 生成 {answer.generation_ms.toFixed(0)} ms</span>
              </div>
              <p>{answer.answer}</p>
              {answer.mode === 'local_evidence' && <div className="assistant-mode-note">模型服务未参与本次生成；当前内容为数据库检索后的原始证据摘录。</div>}
              {answer.mode === 'refused' && <div className="assistant-mode-note assistant-mode-note--warning">未检索到足够证据，系统已停止生成，避免形成无依据结论。</div>}
              {answer.citations.length > 0 && (
                <div className="assistant-citations" aria-label="本次回答引用">
                  <span>证据来源</span>
                  {answer.citations.map((citation) => (
                    <details key={citation.chunk_id} className="assistant-citation">
                      <summary><code>{citation.source_path}</code><b>{citation.score.toFixed(2)}</b></summary>
                      <p>{citation.excerpt}</p>
                      <small>{citation.collection} · {citation.title}</small>
                    </details>
                  ))}
                </div>
              )}
            </article>
          )}

          <form className="assistant-composer" onSubmit={submitQuestion}>
            <label htmlFor="assistant-question">向智能研判助手提问</label>
            <div>
              <input
                id="assistant-question"
                value={question}
                placeholder="例如：健康风险为什么改变了本次发送优先级？"
                onChange={(event) => setQuestion(event.target.value)}
                disabled={loading}
              />
              <button type="submit" aria-label="发送问题" disabled={loading || !question.trim()}>
                {loading ? '研判中' : '发送'}
              </button>
            </div>
          </form>
        </div>

        <aside className="assistant-context" aria-label="助手上下文">
          <div>
            <span className="assistant-context__label">KNOWLEDGE BASE</span>
            <h2>SQLite 知识库</h2>
            <div className="assistant-kpis">
              <span><strong>{knowledge?.status.document_count ?? '—'}</strong>文档</span>
              <span><strong>{knowledge?.status.chunk_count ?? '—'}</strong>片段</span>
              <span><strong>{knowledge?.status.collection_count ?? '—'}</strong>集合</span>
            </div>
            <p className="assistant-retrieval-engine">{knowledge?.status.retrieval ?? '正在读取检索引擎状态…'}</p>
            <div className="assistant-collections">
              {knowledge?.collections.map((collection) => (
                <div key={collection.name}><span>{collection.name}</span><b>{collection.documents} / {collection.chunks}</b></div>
              ))}
            </div>
          </div>
          <div>
            <span className="assistant-context__label">RAG PIPELINE</span>
            <h2>回答生成路径</h2>
            <ol className="rag-pipeline">
              <li><i>01</i><span>问题解析<small>绑定当前运行上下文</small></span></li>
              <li><i>02</i><span>证据检索<small>全文索引与相关度排序</small></span></li>
              <li><i>03</i><span>约束生成<small>仅使用命中证据回答</small></span></li>
              <li><i>04</i><span>来源回传<small>显示路径、片段与得分</small></span></li>
            </ol>
          </div>
          <div>
            <span className="assistant-context__label">QUICK ANALYSIS</span>
            <h2>建议提问</h2>
            <div className="suggested-questions">
              {SUGGESTED_QUESTIONS.map((item) => (
                <button
                  key={item}
                  type="button"
                  onClick={() => askSuggestedQuestion(item)}
                >
                  {item}
                </button>
              ))}
            </div>
          </div>
        </aside>
      </div>
    </section>
  )
}
