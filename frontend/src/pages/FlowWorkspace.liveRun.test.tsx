import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'

import { RunProvider } from '../state/RunContext'
import type { RunController } from '../state/useRun'
import { FlowWorkspace } from './FlowWorkspace'

describe('live flow workspace', () => {
  it('shows the shared backend run and advances from its events', () => {
    const controller: RunController = {
      state: {
        kind: 'online',
        runId: 'run_shared_live_42',
        status: { run_id: 'run_shared_live_42', status: 'running', progress: 0.7, active_policies: ['edf', 'learned'], error: null },
        results: null,
        events: [{
          event_id: 8,
          run_id: 'run_shared_live_42',
          policy_id: 'learned',
          sim_time_s: 240,
          event_type: 'sent',
          task_id: 'T-101',
          block_id: 1,
          payload_bytes: 1024,
          overhead_bytes: 32,
          energy_Wh: 0.01,
          reason_code: null,
          data: null,
        }],
        offline: false,
        error: null,
      },
      create: vi.fn(), resume: vi.fn(), refresh: vi.fn(), abort: vi.fn(), exportZip: vi.fn(),
    }

    render(<RunProvider controller={controller}><FlowWorkspace /></RunProvider>)

    const status = screen.getByRole('region', { name: '工程运行状态' })
    expect(status).toHaveTextContent('在线任务执行')
    expect(status).toHaveTextContent('任务服务在线')
    expect(status).toHaveTextContent('run_shared_live_42')
    expect(status).toHaveTextContent('05 / 06')
    expect(screen.getByRole('heading', { name: '发送/确认', level: 2 })).toBeInTheDocument()
    expect(screen.getByText('发送 1')).toBeInTheDocument()
    expect(screen.getByText('T-101 · block 1 · 1024 B')).toBeInTheDocument()
    expect(screen.queryByText('链路已暂停 · 等待操作')).not.toBeInTheDocument()
    const summary = screen.getByLabelText('当前步骤在线摘要')
    expect(summary).toHaveTextContent('发送1')
    expect(summary).toHaveTextContent('确认0')
    expect(summary).toHaveTextContent('丢失0')
  })

  it('shows authoritative health context during the forecast stage', () => {
    const controller: RunController = {
      state: {
        kind: 'online', runId: 'run-health-42',
        status: { run_id: 'run-health-42', status: 'running', progress: 0.2, active_policies: ['edf'], error: null },
        results: null,
        events: [{ event_id: 2, run_id: 'run-health-42', policy_id: 'edf', sim_time_s: 2,
          event_type: 'snapshot', task_id: null, block_id: null, payload_bytes: 0, overhead_bytes: 0,
          energy_Wh: 0, reason_code: null, data: { soc_est: 0.58, energy_est_Wh: 7,
            energy_lower_Wh: 6.05, queue_count: 2, forecast_energy_band: null,
            policy_version: 'edf-v1', evaluation_truth: null, reason_codes: ['FORECAST_BAND_UNAVAILABLE'] } }],
        context: {
          run_id: 'run-health-42', status: 'running', data_source: 'configured_run',
          health: { soc_est: 0.6, soc_lower: 0.55, capacity_Wh_est: 12, capacity_lower_Wh: 11,
            energy_lower_Wh: 6.05, rul_est: null, rul_unit: null, uncertainty_method: 'residual_quantile',
            model_version: 'health-v1', observed_at_s: 0, available_at_s: 0, reason_codes: ['RUL_UNAVAILABLE'] },
          forecast_windows: [{ window_id: 'W1', start_s: 0, end_s: 40,
            rate_profile: [{ time_s: 0, robust_bps: 8000, fast_bps: 16000 }],
            loss_profile: [{ time_s: 0, robust_loss_prob: 0.05, fast_loss_prob: 0.1 }],
            source: 'forecast', forecast_version: 'forecast-v1' }],
          tasks: [], latest_snapshot: null, forecast_version: 'forecast-v1', evidence: ['config.json'],
        },
        offline: false, error: null,
      },
      create: vi.fn(), resume: vi.fn(), refresh: vi.fn(), abort: vi.fn(), exportZip: vi.fn(),
    }

    render(<RunProvider controller={controller}><FlowWorkspace /></RunProvider>)

    expect(screen.getByRole('heading', { name: '窗口预测', level: 2 })).toBeInTheDocument()
    expect(screen.getByLabelText('健康与窗口预测详情')).toHaveTextContent('在线运行数据')
    expect(screen.getByLabelText('健康与窗口预测详情')).toHaveTextContent('60.0%')
    expect(screen.getByLabelText('健康与窗口预测详情')).toHaveTextContent('health-v1')
    expect(screen.getByLabelText('健康与窗口预测详情')).toHaveTextContent('RUL_UNAVAILABLE')
  })
})
