/**
 * 数据源状态指示（接入 useRun）：
 * - 有已存 run_id → 自动恢复并轮询，不重复创建；
 * - 未连接 → 明确展示场景仿真数据而非假装在线；
 * - transport 失败 → offline 横幅＋重试；
 * - 只有 completed 显示正式结果标识。
 *
 * 页面已持有 useRun 时通过 `controller` 注入，避免重复客户端与重复轮询。
 */

import { useEffect, useState } from 'react'

import type { RunApi } from '../api/runs'
import { DEFAULT_BASE_URL, RUN_ID_STORAGE_KEY, useRun, type RunController } from '../state/useRun'

interface RunSourceBadgeProps {
  api?: RunApi
  storage?: Storage
  controller?: RunController
}

export function RunSourceBadge({ api, storage, controller }: RunSourceBadgeProps) {
  const own = useRun({ api, storage, baseUrl: DEFAULT_BASE_URL })
  const { state, resume, refresh } = controller ?? own
  const [polling, setPolling] = useState(false)
  const [manualRunId, setManualRunId] = useState('')

  useEffect(() => {
    if (controller) return
    const source = storage ?? window.localStorage
    const stored = source.getItem(RUN_ID_STORAGE_KEY)
    if (stored) {
      void resume(stored)
    }
  }, [storage, resume, controller])

  const statusName = state.kind === 'online' ? state.status?.status : undefined
  const onlineRunId = state.kind === 'online' ? state.runId : null

  useEffect(() => {
    if (state.kind !== 'online') {
      setPolling(false)
      return
    }
    const active = statusName === 'queued' || statusName === 'running'
    setPolling(active)
    if (!active || controller) return
    const timer = window.setInterval(() => void refresh(), 2000)
    return () => window.clearInterval(timer)
  }, [state.kind, statusName, onlineRunId, refresh, controller])

  if (state.kind === 'idle') {
    return (
      <div className="source-badge source-badge--fixture" role="status">
        <strong>场景仿真数据</strong>
        <span>当前运行标准仿真场景；连接任务服务后可切换为在线任务执行。</span>
        <label className="source-manual">
          已有任务实例编号？
          <input
            value={manualRunId}
            onChange={(event) => setManualRunId(event.target.value)}
            placeholder="run_xxxxxxxx"
            aria-label="手动输入 run_id"
          />
          <button type="button" onClick={() => manualRunId.trim() && resume(manualRunId.trim())}>
            恢复
          </button>
        </label>
      </div>
    )
  }

  if (state.kind === 'fixture') {
    return (
      <div className="source-badge source-badge--fixture" role="status">
        <strong>场景仿真数据</strong>
        <span>{state.note}</span>
      </div>
    )
  }

  const { runId, status, results, offline, error } = state
  if (offline) {
    return (
      <div className="source-badge source-badge--offline" role="alert">
        <strong>服务连接失败</strong>
        <span>{error ?? '请求未到达服务'}；已保留最后一次已确认状态。</span>
        <button type="button" onClick={() => void refresh()}>重试</button>
      </div>
    )
  }

  if (error) {
    return (
      <div className="source-badge source-badge--error" role="alert">
        <strong>运行异常</strong>
        <span>{error}</span>
        <button type="button" onClick={() => void refresh()}>刷新</button>
      </div>
    )
  }

  const statusLabel = status?.status ?? 'unknown'
  return (
    <div className="source-badge source-badge--online" role="status">
        <strong>任务服务已连接</strong>
      <span className="mono">{runId}</span>
      <span>
        {statusLabel === 'completed'
          ? `已完成${results ? ' · 最终结果可用' : ' · 读取结果中'}`
          : statusLabel === 'running'
            ? `运行中${polling ? ' · 自动轮询' : ''}${status?.progress !== null && status?.progress !== undefined ? ` ${Math.round(status.progress * 100)}%` : ''}`
            : statusLabel === 'failed'
              ? '失败 · 保留运行记录，不显示最终指标'
              : statusLabel === 'queued'
                ? '排队中'
                : '未知状态'}
      </span>
    </div>
  )
}
