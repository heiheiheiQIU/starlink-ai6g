import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'

import { ComparePage } from './ComparePage'

describe('compare page', () => {
  it('marks fixture data and invalidates old results on config change', async () => {
    const user = userEvent.setup()
    render(<ComparePage />)

    expect(screen.getAllByText(/标准仿真场景|场景仿真数据/).length).toBeGreaterThan(0)
    expect(screen.getByText('EDF 能源约束基线')).toBeInTheDocument()
    expect(screen.getByText(/58\.3%/)).toBeInTheDocument()

    await user.selectOptions(screen.getByLabelText('负载'), '2')
    expect(screen.getByRole('alert')).toHaveTextContent(/已转入历史记录/)
    expect(screen.queryByText(/新任务实例已创建/)).not.toBeInTheDocument()

    await user.click(screen.getByRole('button', { name: '新建任务实例并重算' }))
    expect(screen.getByRole('status')).toHaveTextContent(/新的标准仿真场景已创建/)
  })

  it('keeps both policy series on the same axis contract', () => {
    render(<ComparePage />)
    expect(screen.getAllByRole('img', { name: /同时间轴/ })).toHaveLength(2)
    expect(screen.getByText(/policy_id 严格隔离/)).toBeInTheDocument()
  })
})
