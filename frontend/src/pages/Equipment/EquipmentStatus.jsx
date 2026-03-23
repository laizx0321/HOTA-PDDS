import React from 'react'
import { Card, Row, Col, Statistic, Tag, Table } from 'antd'
import ReactECharts from 'echarts-for-react'

function EquipmentStatus() {
  const columns = [
    { title: '设备编码', dataIndex: 'device_code', key: 'device_code' },
    { title: '设备名称', dataIndex: 'device_name', key: 'device_name' },
    { title: '车间', dataIndex: 'workshop', key: 'workshop' },
    { title: '状态', dataIndex: 'status', key: 'status', render: (status) => {
      const colorMap = { running: 'green', idle: 'blue', fault: 'red', maintain: 'orange' }
      const textMap = { running: '运行中', idle: '待机', fault: '故障', maintain: '维护' }
      return <Tag color={colorMap[status]}>{textMap[status]}</Tag>
    }},
    { title: 'OEE', dataIndex: 'oee', key: 'oee', render: (val) => `${val}%` },
  ]

  const ganttOption = {
    title: { text: '设备状态时间线' },
    tooltip: { trigger: 'axis' },
    xAxis: { type: 'time' },
    yAxis: { type: 'category', data: ['设备#001', '设备#002', '设备#003'] },
    series: [{ type: 'bar', data: [] }]
  }

  return (
    <div>
      <Row gutter={16} style={{ marginBottom: 16 }}>
        <Col span={6}><Card><Statistic title="运行中" value={35} valueStyle={{ color: '#52c41a' }} /></Card></Col>
        <Col span={6}><Card><Statistic title="待机" value={8} valueStyle={{ color: '#1890ff' }} /></Card></Col>
        <Col span={6}><Card><Statistic title="故障" value={3} valueStyle={{ color: '#ff4d4f' }} /></Card></Col>
        <Col span={6}><Card><Statistic title="维护" value={2} valueStyle={{ color: '#faad14' }} /></Card></Col>
      </Row>
      <Card title="设备状态甘特图" style={{ marginBottom: 16 }}>
        <ReactECharts option={ganttOption} style={{ height: 300 }} />
      </Card>
      <Card title="设备列表">
        <Table columns={columns} dataSource={[]} rowKey="id" />
      </Card>
    </div>
  )
}

export default EquipmentStatus
