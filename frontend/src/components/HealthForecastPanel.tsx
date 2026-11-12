import type { RunContextResponse } from '../types/contracts'


interface HealthForecastPanelProps {
  context: RunContextResponse
  source: 'standard' | 'online'
}

export const STANDARD_FORECAST_CONTEXT: RunContextResponse = {
  run_id: 'standard-scenario',
  status: 'completed',
  data_source: 'standard_scenario',
  health: {
    soc_est: 0.5, soc_lower: 0.49, capacity_Wh_est: 20, capacity_lower_Wh: 20,
    energy_lower_Wh: 9.8, rul_est: null, rul_unit: null,
    uncertainty_method: 'synthetic_fixed_bounds', model_version: 'sandbox-axis-v1',
    observed_at_s: 0, available_at_s: 0, reason_codes: ['RUL_UNAVAILABLE'],
  },
  forecast_windows: [{
    window_id: 'W1', start_s: 0, end_s: 32,
    rate_profile: [{ time_s: 0, robust_bps: 16384, fast_bps: 32768 }],
    loss_profile: [{ time_s: 0, robust_loss_prob: 0.1, fast_loss_prob: 0.1 }],
    source: 'standard_scenario', forecast_version: 'sandbox-axis-v1',
  }],
  tasks: [], latest_snapshot: null, forecast_version: 'sandbox-axis-v1',
  evidence: ['standard scenario'],
}

function percent(value: number): string {
  return `${(value * 100).toFixed(1)}%`
}

function wh(value: number): string {
  return `${value.toFixed(value < 10 ? 3 : 2)} Wh`
}

export function HealthForecastPanel({ context, source }: HealthForecastPanelProps) {
  const { health, forecast_windows: windows, latest_snapshot: snapshot } = context
  return (
    <section className="health-forecast" aria-label="健康与窗口预测详情" data-source={source}>
      <header className="health-forecast__header">
        <div>
          <span className="live-pill">{source === 'online' ? '在线运行数据' : '场景仿真数据'}</span>
          <h3>电池健康与通信窗口联合预测</h3>
          <p>{source === 'online' ? `来源任务 ${context.run_id}` : '来源：标准仿真场景 · 支持交互推演与结果追溯'}</p>
        </div>
        <div className="health-forecast__version">
          <span>预测版本</span><strong>{context.forecast_version ?? '未提供'}</strong>
          <small>{health.uncertainty_method}</small>
        </div>
      </header>

      <div className="health-forecast__metrics">
        <article><span>SOC估计</span><strong>{percent(health.soc_est)}</strong><small>保守下界 {percent(health.soc_lower)}</small></article>
        <article><span>容量估计</span><strong>{wh(health.capacity_Wh_est)}</strong><small>保守下界 {wh(health.capacity_lower_Wh)}</small></article>
        <article><span>可用能量下界</span><strong>{wh(health.energy_lower_Wh)}</strong><small>安全约束直接输入</small></article>
        <article><span>剩余寿命 RUL</span><strong>{health.rul_est === null ? '暂不可用' : `${health.rul_est} ${health.rul_unit ?? ''}`}</strong><small>{health.reason_codes.join(' · ') || '已提供预测值'}</small></article>
      </div>

      <div className="health-forecast__meta">
        <span><small>健康模型</small><strong>{health.model_version}</strong></span>
        <span><small>观测时刻</small><strong>{health.observed_at_s.toFixed(1)} s</strong></span>
        <span><small>可用时刻</small><strong>{health.available_at_s.toFixed(1)} s</strong></span>
        <span><small>最新快照 · t={context.status === 'running' ? '运行中' : context.status}</small><strong>{snapshot ? `${wh(snapshot.energy_est_Wh)} / 下界 ${wh(snapshot.energy_lower_Wh)}` : '等待事件'}</strong></span>
      </div>

      <div className="health-window-list" aria-label="预测窗口列表">
        {windows.map((window) => {
          const rate = window.rate_profile[0]
          const loss = window.loss_profile[0]
          return (
            <article key={window.window_id}>
              <div><strong>{window.window_id} · {window.start_s}–{window.end_s} s</strong><small>{window.source}</small></div>
              <span><small>稳健 / 高速速率</small><strong>{(rate.robust_bps / 1000).toFixed(2)} / {(rate.fast_bps / 1000).toFixed(2)} kbps</strong></span>
              <span><small>稳健 / 高速丢失</small><strong>{percent(loss.robust_loss_prob)} / {percent(loss.fast_loss_prob)}</strong></span>
            </article>
          )
        })}
      </div>
      {snapshot?.forecast_energy_band === null ? (
        <p className="health-forecast__notice">预测能量区间暂不可用 · {snapshot.reason_codes.join(' · ')}</p>
      ) : null}
    </section>
  )
}
