export type AssistantMode = 'model_api' | 'local_evidence' | 'refused'

export interface AssistantStatus {
  mode: 'model_api' | 'local_evidence'
  provider_configured: boolean
  model: string | null
  database: 'sqlite'
  retrieval: string
  last_indexed_at: string | null
  collection_count: number
  document_count: number
  chunk_count: number
}

export interface KnowledgeCollection {
  name: string
  documents: number
  chunks: number
}

export interface RetrievalLog {
  query_summary: string
  hit_count: number
  mode: string
  created_at: string
}

export interface AssistantCitation {
  chunk_id: number
  collection: string
  title: string
  source_path: string
  excerpt: string
  score: number
}

export interface AssistantAnswer {
  mode: AssistantMode
  answer: string
  model: string | null
  run_id: string | null
  citations: AssistantCitation[]
  retrieval: AssistantCitation[]
  retrieval_ms: number
  generation_ms: number
  degraded_reason: string | null
}

export interface KnowledgeOverview {
  status: AssistantStatus
  collections: KnowledgeCollection[]
  recent_retrievals: RetrievalLog[]
}

export class AssistantTransportError extends Error {
  constructor(message: string) {
    super(message)
    this.name = 'AssistantTransportError'
  }
}

export interface AssistantApiOptions {
  baseUrl: string
  fetchFn?: typeof fetch
}

const JSON_HEADERS = { 'Content-Type': 'application/json' }

export function createAssistantApi({ baseUrl, fetchFn }: AssistantApiOptions) {
  const base = baseUrl.replace(/\/+$/, '')
  const fetcher = fetchFn ?? ((...args: Parameters<typeof fetch>) => fetch(...args))

  async function request<T>(path: string, init?: RequestInit): Promise<T> {
    let response: Response
    try {
      response = await fetcher(`${base}${path}`, init)
    } catch (cause) {
      throw new AssistantTransportError(`未连接到智能研判服务：${cause instanceof Error ? cause.message : String(cause)}`)
    }
    if (!response.ok) {
      let message = `智能研判服务返回 HTTP ${response.status}`
      try {
        const body = await response.json() as { message?: string }
        if (body.message) message = body.message
      } catch {
        // Keep the bounded public error; never expose an HTML/provider body.
      }
      throw new AssistantTransportError(message)
    }
    try {
      return await response.json() as T
    } catch {
      throw new AssistantTransportError('智能研判服务返回了无法解析的数据')
    }
  }

  return {
    getStatus(): Promise<AssistantStatus> {
      return request('/assistant/status')
    },
    getKnowledge(): Promise<KnowledgeOverview> {
      return request('/assistant/knowledge')
    },
    chat(question: string, runId?: string | null): Promise<AssistantAnswer> {
      return request('/assistant/chat', {
        method: 'POST',
        headers: JSON_HEADERS,
        body: JSON.stringify({ question, ...(runId ? { run_id: runId } : {}) }),
      })
    },
  }
}

export type AssistantApi = ReturnType<typeof createAssistantApi>
