import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import type { RunContextResponse } from '../types/contracts'
import { HealthForecastPanel } from './HealthForecastPanel'


const CONTEXT: RunContextResponse = {
  run_id: 'sandbox_run_42', status: 'running', data_source: 'standard_scenario',
  health: {
    soc_est: 0.5, soc_lower: 0.49, capacity_Wh_est: 20, capacity_lower_Wh: 19.6,
    energy_lower_Wh: 9.604, rul_est: null, rul_unit: null,
    uncertainty_method: 'synthetic_fixed_bounds', model_version: 'sandbox-axis-v1',
    observed_at_s: 0, available_at_s: 0, reason_codes: ['RUL_UNAVAILABLE'],
  },
  forecast_windows: [{
    window_id: 'W1', start_s: 0, end_s: 32,
    rate_profile: [{ time_s: 0, robust_bps: 16384, fast_bps: 32768 }],
    loss_profile: [{ time_s: 0, robust_loss_prob: 0.1, fast_loss_prob: 0.1 }],
    source: 'synthetic', forecast_version: 'sandbox-axis-v1',
  }],
  tasks: [],
  latest_snapshot: {
    soc_est: 0.485, energy_est_Wh: 9.7, energy_lower_Wh: 9.5, queue_count: 2,
    forecast_energy_band: null, policy_version: 'manual-r3-v1', evaluation_truth: null,
    reason_codes: ['FORECAST_BAND_UNAVAILABLE'],
  },
  forecast_version: 'sandbox-axis-v1', evidence: ['compiled_config.json', 'events.jsonl'],
}


describe('health forecast panel', () => {
  it('shows complete source health, uncertainty and window fields', () => {
    render(<HealthForecastPanel context={CONTEXT} source="online" />)

    expect(screen.getByText('在线运行数据')).toBeInTheDocument()
    expect(screen.getByText('50.0%')).toBeInTheDocument()
    expect(screen.getByText(/保守下界 49.0%/)).toBeInTheDocument()
    expect(screen.getByText('20.00 Wh')).toBeInTheDocument()
    expect(screen.getByText(/保守下界 19.60 Wh/)).toBeInTheDocument()
    expect(screen.getByText('9.604 Wh')).toBeInTheDocument()
    expect(screen.getByText('暂不可用')).toBeInTheDocument()
    expect(screen.getByText('RUL_UNAVAILABLE')).toBeInTheDocument()
    expect(screen.getAllByText('sandbox-axis-v1')).toHaveLength(2)
    expect(screen.getByText('W1 · 0–32 s')).toBeInTheDocument()
    expect(screen.getByText('16.38 / 32.77 kbps')).toBeInTheDocument()
    expect(screen.getByText('10.0% / 10.0%')).toBeInTheDocument()
    expect(screen.getByText('最新快照 · t=运行中')).toBeInTheDocument()
    expect(screen.getByText(/预测能量区间暂不可用/)).toBeInTheDocument()
  })

  it('keeps standard scenario visually distinct from online data', () => {
    render(<HealthForecastPanel context={{ ...CONTEXT, run_id: 'standard' }} source="standard" />)
    expect(screen.getByText('标准场景数据')).toBeInTheDocument()
    expect(screen.getByText(/用于交互说明，不作为正式实验结果/)).toBeInTheDocument()
  })
})
