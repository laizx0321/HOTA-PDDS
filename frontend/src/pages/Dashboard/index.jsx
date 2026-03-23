import React, { useState, useEffect } from 'react'
import { Card, Row, Col, Statistic, List, Typography, Tag, Button, message } from 'antd'
import { ArrowUpOutlined, CheckCircleOutlined, CloseCircleOutlined, ReloadOutlined } from '@ant-design/icons'
import ReactECharts from 'echarts-for-react'
import request from '../../services/request'

const { Title } = Typography

function Dashboard() {
  const [healthStatus, setHealthStatus] = useState(null)
  const [loading, setLoading] = useState(false)

  // 调用健康检查接口
  const fetchHealthStatus = async () => {
    setLoading(true)
    try {
      const res = await request.get('/health/')
      setHealthStatus(res)
      message.success('后端连接正常')
    } catch (error) {
      setHealthStatus({ status: 'error', error: error.message })
      message.error('后端连接失败')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchHealthStatus()
  }, [])

  // 产量趋势图配置
  const outputTrendOption = {
    title: { text: '今日产量趋势' },
    tooltip: { trigger: 'axis' },
    xAxis: { type: 'category', data: ['08:00', '10:00', '12:00', '14:00', '16:00', '18:00'] },
    yAxis: { type: 'value' },
    series: [{ data: [820, 932, 901, 934, 1290, 1330], type: 'line', smooth: true }]
  }

  // 设备状态分布配置
  const equipmentStatusOption = {
    title: { text: '设备状态分布' },
    tooltip: { trigger: 'item' },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      data: [
        { value: 35, name: '运行中' },
        { value: 8, name: '待机' },
        { value: 3, name: '故障' },
        { value: 2, name: '维护' },
      ]
    }]
  }

  return (
    <div>
      <Title level={4}>生产总览</Title>

      {/* 系统状态卡片 - 前后端联调验证 */}
      <Card
        title="系统连接状态"
        style={{ marginBottom: 16 }}
        extra={<Button icon={<ReloadOutlined />} onClick={fetchHealthStatus} loading={loading}>刷新</Button>}
      >
        <Row gutter={16}>
          <Col span={8}>
            <Card size="small">
              <Statistic
                title="后端服务"
                value={healthStatus?.status === 'ok' ? '正常' : '异常'}
                prefix={healthStatus?.status === 'ok' ? <CheckCircleOutlined style={{ color: '#52c41a' }} /> : <CloseCircleOutlined style={{ color: '#ff4d4f' }} />}
                valueStyle={{ color: healthStatus?.status === 'ok' ? '#52c41a' : '#ff4d4f' }}
              />
            </Card>
          </Col>
          <Col span={8}>
            <Card size="small">
              <Statistic
                title="数据库"
                value={healthStatus?.services?.database === 'ok' ? '正常' : '异常'}
                prefix={healthStatus?.services?.database === 'ok' ? <CheckCircleOutlined style={{ color: '#52c41a' }} /> : <CloseCircleOutlined style={{ color: '#ff4d4f' }} />}
                valueStyle={{ color: healthStatus?.services?.database === 'ok' ? '#52c41a' : '#ff4d4f' }}
              />
            </Card>
          </Col>
          <Col span={8}>
            <Card size="small">
              <Statistic
                title="响应时间"
                value={healthStatus?.timestamp ? new Date(healthStatus.timestamp).toLocaleString() : '-'}
                valueStyle={{ fontSize: 14 }}
              />
            </Card>
          </Col>
        </Row>
      </Card>

      {/* 核心指标卡片 */}
      <Row gutter={16} style={{ marginBottom: 24 }}>
        <Col span={6}>
          <Card>
            <Statistic title="今日产量" value={12580} suffix="件" />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic title="完成率" value={96.5} suffix="%" prefix={<ArrowUpOutlined />} valueStyle={{ color: '#3f8600' }} />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic title="设备OEE" value={87.3} suffix="%" />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic title="在线设备" value={45} suffix="/ 48 台" />
          </Card>
        </Col>
      </Row>

      {/* 图表区域 */}
      <Row gutter={16}>
        <Col span={12}>
          <Card title="产量趋势">
            <ReactECharts option={outputTrendOption} style={{ height: 300 }} />
          </Card>
        </Col>
        <Col span={12}>
          <Card title="设备状态分布">
            <ReactECharts option={equipmentStatusOption} style={{ height: 300 }} />
          </Card>
        </Col>
      </Row>

      {/* 底部区域 */}
      <Row gutter={16} style={{ marginTop: 16 }}>
        <Col span={12}>
          <Card title="产线产量排名">
            <List
              dataSource={[
                { name: '产线A', output: 3200 },
                { name: '产线B', output: 2800 },
                { name: '产线C', output: 2500 },
                { name: '产线D', output: 2100 },
              ]}
              renderItem={(item, index) => (
                <List.Item>
                  <span>{index + 1}. {item.name}</span>
                  <span>{item.output} 件</span>
                </List.Item>
              )}
            />
          </Card>
        </Col>
        <Col span={12}>
          <Card title="异常告警">
            <List
              dataSource={[
                { time: '14:32', msg: '设备#003故障告警' },
                { time: '13:15', msg: '产线B产量低于预期' },
                { time: '11:48', msg: '库存预警：物料A库存不足' },
              ]}
              renderItem={(item) => (
                <List.Item>
                  <span style={{ color: '#ff4d4f' }}>[{item.time}]</span>
                  <span>{item.msg}</span>
                </List.Item>
              )}
            />
          </Card>
        </Col>
      </Row>
    </div>
  )
}

export default Dashboard
