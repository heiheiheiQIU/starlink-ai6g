import { FormEvent, useMemo, useState } from 'react'

import { createAssistantApi, type AssistantApi } from '../api/assistant'
import { useOptionalSharedRun } from '../state/RunContext'
import { DEFAULT_BASE_URL } from '../state/useRun'

const QUICK_QUESTIONS = ['这些数字来自哪里？', 'AI 控制了通信的什么？', '当前依据能支持哪些结论？']

interface FloatingAssistantProps {
  onOpenAssistant: () => void
  api?: AssistantApi
}

export function FloatingAssistant({ onOpenAssistant, api: injectedApi }: FloatingAssistantProps) {
  const sharedRun = useOptionalSharedRun()
  const api = useMemo(() => injectedApi ?? createAssistantApi({ baseUrl: DEFAULT_BASE_URL }), [injectedApi])
  const runId = sharedRun?.state.kind === 'online' ? sharedRun.state.runId : null
  const [open, setOpen] = useState(false)
  const [question, setQuestion] = useState('')
  const [answer, setAnswer] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)

  async function ask(value: string) {
    const trimmed = value.trim()
    if (!trimmed || loading) return
    setLoading(true)
    setAnswer(null)
    try {
      const response = await api.chat(trimmed, runId)
      setAnswer(response.answer)
    } catch {
      setAnswer('智能研判服务暂时不可用，未生成回答。请打开完整研判页检查服务与知识库状态。')
    } finally {
      setLoading(false)
    }
  }

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    void ask(question)
    setQuestion('')
  }

  return (
    <>
      <button
        className="floating-orb"
        type="button"
        aria-label="打开智能研判"
        aria-expanded={open}
        onClick={() => setOpen((value) => !value)}
      >
        ✦
      </button>
      {open ? (
        <aside className="floating-panel" aria-label="智能研判面板">
          <header>
            <strong>星地智调 · 智能研判</strong>
            <small>实时检索项目证据并回传来源</small>
          </header>
          <div className="floating-panel__body">
            {loading ? <p className="floating-answer">正在检索证据…</p> : null}
            {answer ? <p className="floating-answer">{answer}</p> : null}
            <div className="quick-chips">
              {QUICK_QUESTIONS.map((item) => (
                <button
                  className="chip"
                  key={item}
                  type="button"
                  onClick={() => void ask(item)}
                  disabled={loading}
                >
                  {item}
                </button>
              ))}
            </div>
            <button className="link-button" type="button" onClick={onOpenAssistant}>
              打开完整对话页 ▸
            </button>
          </div>
          <form className="floating-panel__input" onSubmit={submit}>
            <input
              aria-label="向智能研判提问"
              placeholder="快速提问…"
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              disabled={loading}
            />
            <button type="submit" disabled={loading || !question.trim()}>发送</button>
          </form>
        </aside>
      ) : null}
    </>
  )
}
