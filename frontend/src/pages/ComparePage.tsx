import { useState } from 'react'

import { RealRunPanel } from '../components/RealRunPanel'
import { RunResultComparison } from '../components/RunResultComparison'
import { FormalResultsSource } from '../components/FormalResultsPanel'
import {
  COMPARE_AXIS,
  COMPARE_SCENARIO_LABELS,
  FIXTURE_METRICS,
  FIXTURE_SERIES,
  type PolicyMetricRow,
} from '../domain/compare'
import { useOptionalRunHistory, useOptionalSharedRun } from '../state/RunContext'
import { useRun } from '../state/useRun'

function seriesPath(values: readonly number[], width: number, height: number): string {
  const max = Math.max(...values, 1)
  return values
    .map((value, index) => {
      const x = 8 + (index / (values.length - 1)) * (width - 16)
      const y = height - 10 - (value / max) * (height - 28)
      return `${index === 0 ? 'M' : 'L'}${x.toFixed(1)},${y.toFixed(1)}`
    })
    .join(' ')
}

function Chart({ values, color }: { values: readonly number[]; color: string }) {
  return (
    <svg
      className="compare-chart"
      viewBox="0 0 560 170"
      role="img"
      aria-label="同时间轴累计完整交付任务数（场景仿真数据）"
    >
      <line x1="8" y1="8" x2="8" y2="160" stroke="rgba(255,255,255,0.08)" />
      <line x1="8" y1="160" x2="552" y2="160" stroke="rgba(255,255,255,0.08)" />
      <path d={seriesPath(values, 560, 170)} fill="none" stroke={color} strokeWidth="2.5" />
    </svg>
  )
}

function MetricTable({ rows }: { rows: readonly PolicyMetricRow[] }) {
  return (
    <table className="console-table">
      <thead>
        <tr>
          <th>指标</th>
          <th>EDF 基线</th>
          <th>learned</th>
          <th>差异</th>
          <th>口径说明</th>
        </tr>
      </thead>
      <tbody>
        {rows.map((row) => (
          <tr key={row.metric}>
            <td>{row.metric}</td>
            <td className="mono">{row.edf}</td>
            <td className="mono">{row.learned}</td>
            <td>
              <span className={`diff-badge diff-badge--${row.diffKind}`}>{row.diff}</span>
            </td>
            <td className="table-note">{row.note}</td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}

export function ComparePage() {
  const [load, setLoad] = useState(1)
  const [energy, setEnergy] = useState(1)
  const [link, setLink] = useState(1)
  const [stale, setStale] = useState(false)
  const [created, setCreated] = useState(false)
  const sharedRun = useOptionalSharedRun()
  const history = useOptionalRunHistory()
  const ownedRun = useRun()
  const run = sharedRun ?? ownedRun

  function touchConfig() {
    setStale(true)
    setCreated(false)
  }

  function createRun() {
    setStale(false)
    setCreated(true)
  }

  return (
    <section className="console-page">
      <header className="console-page__intro">
        <p className="eyebrow">FAIR COMPARISON BENCH</p>
        <h1>策略评估</h1>
        <p>在相同配置、随机种子、外部轨迹与评价口径下评估策略。上方展示可追溯的正式技术结果，下方沙盒用于观察参数变化如何改变单次运行。</p>
      </header>

      <RealRunPanel controller={run} />

      <FormalResultsSource url={import.meta.env.VITE_FORMAL_SUMMARY_URL ?? '/data/formal_v2_technical_summary.json'} />

      {history?.current.kind === 'online' ? (
        <section className="run-history-strip" aria-label="运行对比上下文">
          <div>
            <span>当前任务</span>
            <strong className="mono">{history.current.runId}</strong>
            <small>{history.current.status?.status ?? '状态待同步'} · {history.current.results ? '结果可用' : '结果未完成'}</small>
          </div>
          <span className="run-history-strip__arrow" aria-hidden="true">⇄</span>
          <div>
            <span>上一任务</span>
            {history.previous?.kind === 'online' ? (
              <>
                <strong className="mono">{history.previous.runId}</strong>
                <small>{history.previous.status?.status ?? '状态待同步'} · {history.previous.results ? '结果可用' : '结果未完成'}</small>
              </>
            ) : (
              <strong>暂无上一任务</strong>
            )}
          </div>
          <p>仅对比后端已返回的状态与结果；配置差异等待权威请求摘要，不从页面控件反推。</p>
        </section>
      ) : null}

      {history?.current.kind === 'online' && history.current.results ? (
        <RunResultComparison
          current={history.current.results}
          previous={history.previous?.kind === 'online' ? history.previous.results : null}
        />
      ) : null}

      <div className="compare-config" aria-label="评估配置（标准仿真场景）">
        <label>
          负载
          <select value={load} onChange={(event) => { setLoad(Number(event.target.value)); touchConfig() }}>
            {COMPARE_SCENARIO_LABELS.load.map((label, index) => (
              <option key={label} value={index}>{label}</option>
            ))}
          </select>
        </label>
        <label>
          能量余量
          <select value={energy} onChange={(event) => { setEnergy(Number(event.target.value)); touchConfig() }}>
            {COMPARE_SCENARIO_LABELS.energy.map((label, index) => (
              <option key={label} value={index}>{label}</option>
            ))}
          </select>
        </label>
        <label>
          链路扰动
          <select value={link} onChange={(event) => { setLink(Number(event.target.value)); touchConfig() }}>
            {COMPARE_SCENARIO_LABELS.link.map((label, index) => (
              <option key={label} value={index}>{label}</option>
            ))}
          </select>
        </label>
        <span className="mono chip">seed=42 · 18工况×10轨迹</span>
        <div className="spacer" />
        <button className="primary-button" type="button" onClick={createRun}>
          新建任务实例并重算
        </button>
      </div>

      {stale ? (
        <div className="stale-banner" role="alert">
          ⚠ 配置已变更：上一组标准场景结果已转入历史记录；请新建任务实例后再比较。
        </div>
      ) : null}
      {created ? (
        <div className="created-banner" role="status">
          ✅ 新的标准仿真场景已创建：参数、事件与结果将形成独立运行记录。
        </div>
      ) : null}

      <div className="compare-grid">
        <div className="policy-panel">
          <header className="policy-panel__head">
            <strong>EDF 能源约束基线</strong>
            <span className="chip">规则 · 无模型</span>
          </header>
          <Chart values={FIXTURE_SERIES.map((point) => point.edf)} color="#93a7bd" />
          <p className="panel-note">同一外部轨迹与观测；policy_id=edf。</p>
        </div>
        <div className="policy-panel">
          <header className="policy-panel__head">
            <strong>learned 学习调度（本方案）</strong>
            <span className="chip">policy_v001 · 场景仿真数据</span>
          </header>
          <Chart values={FIXTURE_SERIES.map((point) => point.learned)} color="#8295ad" />
          <p className="panel-note">同一外部轨迹与观测；policy_id=learned。</p>
          <p className="learned-slot-note">
            当前策略版本通过统一接口参与交互仿真；正式效果以版本锁定的配对评估结果为准。
          </p>
        </div>
      </div>

      <div className="console-card">
        <h2>指标对比</h2>
        <MetricTable rows={FIXTURE_METRICS} />
        <p className="panel-note">
          轴刻度（秒）：{COMPARE_AXIS.join(' / ')} · 两策略事件按 policy_id 严格隔离 · 当前为场景仿真数据。
        </p>
        <div className="negative-note">
          结果解释：交互仿真用于验证参数—事件—指标的单次运行链路；上方180条轨迹的正式配对评估负责模型发布判定。参数、随机种子或策略版本变化都会形成新的运行记录，系统完整保留异常事件与负向结果。
        </div>
      </div>
    </section>
  )
}
