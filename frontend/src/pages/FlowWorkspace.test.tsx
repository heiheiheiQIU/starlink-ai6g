import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'

import { FlowWorkspace } from './FlowWorkspace'

describe('six-step operations stage', () => {
  it('exposes a single engineering session for mode, playback and step progress', async () => {
    const user = userEvent.setup()
    render(<FlowWorkspace />)

    expect(screen.getByText('星地健康遥测')).toBeInTheDocument()
    expect(screen.queryByText('XA-202608')).not.toBeInTheDocument()
    const status = screen.getByRole('region', { name: '工程运行状态' })
    expect(status).toHaveTextContent('标准仿真场景')
    expect(status).toHaveTextContent('01 / 06')
    expect(screen.getByTestId('runtime-pulse')).toHaveAttribute('data-phase', 'queued')

    await user.click(screen.getByRole('button', { name: '单步推进' }))
    expect(screen.getByRole('heading', { name: '窗口预测', level: 2 })).toBeInTheDocument()
    expect(screen.getByTestId('runtime-pulse')).toHaveAttribute('data-phase', 'forecasting')

    await user.click(screen.getByRole('button', { name: '切换到在线任务' }))
    expect(status).toHaveTextContent('在线任务执行')
    expect(status).toHaveTextContent('任务服务离线')
  })

  it('navigates the fixed steps and reveals traceable engineer details', async () => {
    const user = userEvent.setup()
    render(<FlowWorkspace />)

    expect(
      screen.getByRole('heading', { name: '任务到达', level: 2 }),
    ).toBeInTheDocument()

    await user.click(screen.getByRole('button', { name: '下一步' }))
    expect(
      screen.getByRole('heading', { name: '窗口预测', level: 2 }),
    ).toBeInTheDocument()

    await user.click(
      screen.getByRole('button', { name: '步骤 5：发送/确认' }),
    )
    expect(
      screen.getByRole('heading', { name: '发送/确认', level: 2 }),
    ).toBeInTheDocument()

    expect(screen.queryByLabelText('工程数据预览')).not.toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: '展开工程师详情' }))

    expect(screen.getAllByText('events.jsonl').length).toBeGreaterThan(0)
    expect(screen.getByLabelText('工程数据预览')).toBeInTheDocument()
    expect(screen.getAllByText(/标准仿真场景/).length).toBeGreaterThan(0)
  })

  it('keeps the approved live interactions and automatic demo controls', async () => {
    const user = userEvent.setup()
    render(<FlowWorkspace />)

    expect(screen.getByText('队列任务 03')).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: '添加异常摘要' }))
    expect(screen.getByText('队列任务 04')).toBeInTheDocument()

    await user.click(screen.getByRole('button', { name: '自动推演' }))
    expect(screen.getByRole('button', { name: '停止推演' })).toBeInTheDocument()
    expect(screen.getByText('AUTO · 3S')).toBeInTheDocument()

    await user.click(
      screen.getByRole('button', { name: '步骤 5：发送/确认' }),
    )
    await user.click(screen.getByRole('button', { name: '注入 ACK 丢失' }))
    expect(screen.getByText(/ACK 已丢失/)).toBeInTheDocument()
  })

  it('shows narration and spotlight during the automatic demo', async () => {
    const user = userEvent.setup()
    render(<FlowWorkspace />)

    expect(screen.queryByTestId('demo-spotlight')).not.toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: '自动推演' }))

    const narration = screen.getByRole('dialog', { name: '演示旁白' })
    expect(narration).toHaveTextContent('任务进入星上队列')
    expect(screen.getByTestId('demo-spotlight')).toBeInTheDocument()

    await user.click(screen.getByRole('button', { name: '下一步' }))
    expect(screen.getByRole('dialog', { name: '演示旁白' })).toHaveTextContent('预测未来可见窗口')

    await user.click(screen.getByRole('button', { name: '停止推演' }))
    expect(screen.queryByTestId('demo-spotlight')).not.toBeInTheDocument()
  })

  it('keeps tasks added at arrival visible in later steps', async () => {
    const user = userEvent.setup()
    render(<FlowWorkspace />)

    await user.click(screen.getByRole('button', { name: '添加异常摘要' }))
    await user.click(screen.getByRole('button', { name: '下一步' }))
    await user.click(screen.getByRole('button', { name: '下一步' }))

    expect(screen.getByRole('button', { name: 'T-104' })).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'T-104' }))
    await user.click(screen.getByRole('button', { name: '运行 AI 评分' }))
    expect(screen.getByText(/综合评分 0.861/)).toBeInTheDocument()
  })

  it('shows quota computation and link legend at decode and confirm steps', async () => {
    const user = userEvent.setup()
    render(<FlowWorkspace />)

    await user.click(screen.getByRole('button', { name: '步骤 4：安全约束决策' }))
    expect(screen.getByText(/本时隙字节配额 = 1024 B/)).toBeInTheDocument()

    await user.click(screen.getByRole('button', { name: '步骤 5：发送/确认' }))
    expect(screen.getByText('光束=数据发送')).toBeInTheDocument()
    expect(screen.getByText('ACK=网关确认回传')).toBeInTheDocument()
  })

  it('keeps GW, SAT, uplink data and the reverse ACK on one shared route', async () => {
    const user = userEvent.setup()
    render(<FlowWorkspace />)

    await user.click(screen.getByRole('button', { name: '步骤 5：发送/确认' }))
    await user.click(screen.getByRole('button', { name: '播放回放' }))

    const linkMap = screen.getByRole('img', { name: 'GW 到 SAT 数据链路' })
    const beamPath = linkMap.querySelector('[data-link-beam]')?.getAttribute('d')
    const uplinkPath = linkMap
      .querySelector('[data-packet="uplink"] animateMotion')
      ?.getAttribute('path')
    const ackPath = linkMap
      .querySelector('[data-packet="ack"] animateMotion')
      ?.getAttribute('path')

    expect(beamPath).toBe('M 112 154 L 688 54')
    expect(uplinkPath).toBe(beamPath)
    expect(ackPath).toBe('M 688 54 L 112 154')

    const uplinkPacket = linkMap.querySelector('[data-packet="uplink"]')
    const ackPacket = linkMap.querySelector('[data-packet="ack"]')
    const gatewayNode = linkMap.querySelector('[data-node="gateway"]')
    expect(
      uplinkPacket?.compareDocumentPosition(gatewayNode as Node) ?? 0,
    ).toEqual(Node.DOCUMENT_POSITION_FOLLOWING)
    expect(ackPacket).toHaveAttribute('opacity', '0')
    expect(ackPacket?.querySelector('set')).toHaveAttribute('begin', '0.9s')

    await user.click(screen.getByRole('button', { name: '注入 ACK 丢失' }))
    expect(linkMap.querySelector('[data-packet="ack"]')).not.toBeInTheDocument()
    expect(linkMap.querySelector('[data-packet="uplink"] animateMotion')?.getAttribute('path')).toBe(beamPath)
  })
})
