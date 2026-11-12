/**
 * 单个 run 的页面状态钩子（C-N3 联调准备）。
 *
 * 纪律：刷新恢复已存在的 run_id（绝不重复 POST）；transport 失败进入 offline 并
 * 保留最后一次已确认状态；只有 completed 才取正式结果；fixture 模式仅在明确未接
 * API 时使用，不伪装"请求成功"。
 */

import { useCallback, useEffect, useRef, useState } from 'react'

import { ApiError, TransportError, createRunApi, type RunApi } from '../api/runs'
import type { Event, RunContextResponse, RunRequest, RunResult, RunStatusResponse } from '../types/contracts'

export type RunSource =
  | { kind: 'idle' }
  | { kind: 'fixture'; note: string }
  | {
      kind: 'online'
      runId: string
      status: RunStatusResponse | null
      results: RunResult | null
      events: Event[] | null
      context?: RunContextResponse | null
      offline: boolean
      error: string | null
    }

/** 空串 = 同源（Vite 代理到实验服务）；需要直连时用 VITE_API_BASE_URL 覆盖。 */
export const DEFAULT_BASE_URL = (import.meta.env.VITE_API_BASE_URL as string | undefined) ?? ''
export const RUN_ID_STORAGE_KEY = 'xingdi.runId'

export interface UseRunOptions {
  baseUrl?: string
  api?: RunApi
  storage?: Storage
}

export interface RunController {
  state: RunSource
  /** create() 内部是否正在执行权威状态轮询；用于避免根组件重复请求。 */
  polling?: boolean
  create: (request: RunRequest) => Promise<void>
  resume: (runId: string) => Promise<void>
  refresh: () => Promise<void>
  abort: () => void
  /** 下载当前 run 的 ZIP 导出（仅 completed；触发浏览器下载）。 */
  exportZip: () => Promise<void>
}

function errorMessage(error: unknown): string {
  if (error instanceof ApiError) return `${error.code}：${error.message}`
  if (error instanceof TransportError) return error.message
  return error instanceof Error ? error.message : String(error)
}

export function useRun(options: UseRunOptions = {}): RunController {
  const apiRef = useRef<RunApi | null>(null)
  if (apiRef.current === null) {
    apiRef.current = options.api ?? createRunApi({ baseUrl: options.baseUrl ?? DEFAULT_BASE_URL })
  }
  const api = apiRef.current
  const storage = options.storage
  const [state, setState] = useState<RunSource>({ kind: 'idle' })
  const [polling, setPolling] = useState(false)
  const controllerRef = useRef<AbortController | null>(null)
  const lastStatusRef = useRef<RunStatusResponse | null>(null)

  function setOnline(runId: string, patch: Partial<Extract<RunSource, { kind: 'online' }>>) {
    setState((current) => {
      const base =
        current.kind === 'online' && current.runId === runId
          ? current
          : { kind: 'online', runId, status: lastStatusRef.current, results: null, events: null, context: null, offline: false, error: null }
      return { ...base, ...patch } as Extract<RunSource, { kind: 'online' }>
    })
  }

  function rememberRunId(runId: string) {
    storage?.setItem(RUN_ID_STORAGE_KEY, runId)
  }

  function clearSignal() {
    controllerRef.current?.abort()
    controllerRef.current = null
  }

  const abort = useCallback(() => {
    controllerRef.current?.abort()
  }, [])

  async function fetchEvents(runId: string): Promise<Event[] | null> {
    try {
      const fetched = await api.getAllEvents(runId, 500)
      return Array.isArray(fetched) ? fetched : []
    } catch {
      return null
    }
  }

  async function fetchContext(runId: string): Promise<RunContextResponse | null> {
    try {
      return await api.getContext(runId)
    } catch {
      return null
    }
  }

  const create = useCallback(
    async (request: RunRequest) => {
      clearSignal()
      const controller = new AbortController()
      controllerRef.current = controller
      setPolling(true)
      try {
        const created = await api.createRun(request)
        rememberRunId(created.run_id)
        lastStatusRef.current = { run_id: created.run_id, status: 'queued', progress: 0, active_policies: request.policy_ids, error: null }
        setState({
          kind: 'online',
          runId: created.run_id,
          status: lastStatusRef.current,
          results: null,
          events: null,
          context: null,
          offline: false,
          error: null,
        })
        const results = await api.pollUntilComplete(created.run_id, {
          signal: controller.signal,
          onStatus: async (status) => {
            lastStatusRef.current = status
            const events = await fetchEvents(created.run_id)
            const context = await fetchContext(created.run_id)
            setOnline(created.run_id, {
              status,
              ...(events === null ? {} : { events }),
              ...(context === null ? {} : { context }),
              offline: false,
              error: null,
            })
          },
        })
        lastStatusRef.current = { run_id: created.run_id, status: 'completed', progress: 1, active_policies: request.policy_ids, error: null }
        const events = await fetchEvents(created.run_id)
        const context = await fetchContext(created.run_id)
        setState({ kind: 'online', runId: created.run_id, status: lastStatusRef.current, results, events, context, offline: false, error: null })
      } catch (error) {
        if (controller.signal.aborted) return
        const offline = error instanceof TransportError
        setOnline(lastStatusRef.current?.run_id ?? '', {
          offline,
          error: errorMessage(error),
        })
      } finally {
        if (controllerRef.current === controller) controllerRef.current = null
        setPolling(false)
      }
    },
    [api, storage],
  )

  const refresh = useCallback(async () => {
    const runId = lastStatusRef.current?.run_id
    if (!runId) return
    try {
      const status = await api.getRunStatus(runId)
      lastStatusRef.current = status
      const events = await fetchEvents(runId)
      const context = await fetchContext(runId)
      setOnline(runId, {
        status,
        ...(events === null ? {} : { events }),
        ...(context === null ? {} : { context }),
        offline: false,
        error: null,
      })
      if (status.status === 'completed') {
        const results = await api.getResults(runId)
        setOnline(runId, { results })
      }
    } catch (error) {
      const offline = error instanceof TransportError
      setOnline(runId, { offline, error: errorMessage(error) })
    }
  }, [api])

  const resume = useCallback(
    async (runId: string) => {
      rememberRunId(runId)
      lastStatusRef.current = { run_id: runId, status: 'running', progress: null, active_policies: [], error: null }
      setState({ kind: 'online', runId, status: lastStatusRef.current, results: null, events: null, context: null, offline: false, error: null })
      await refresh()
    },
    [refresh, storage],
  )

  const exportZip = useCallback(async () => {
    const current = lastStatusRef.current
    if (!current) throw new TransportError('尚无已确认的 run')
    const blob = await api.exportRun(current.run_id)
    const url = URL.createObjectURL(blob)
    const anchor = document.createElement('a')
    anchor.href = url
    anchor.download = `${current.run_id}.zip`
    document.body.appendChild(anchor)
    anchor.click()
    anchor.remove()
    URL.revokeObjectURL(url)
  }, [api])

  useEffect(() => {
    return () => controllerRef.current?.abort()
  }, [])

  return { state, polling, create, resume, refresh, abort, exportZip }
}
