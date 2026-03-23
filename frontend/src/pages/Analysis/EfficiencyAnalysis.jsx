import React from 'react'
import { Card, Row, Col, Form, DatePicker, Button } from 'antd'
import { SearchOutlined } from '@ant-design/icons'
import ReactECharts from 'echarts-for-react'

const { RangePicker } = DatePicker

function EfficiencyAnalysis() {
  const oeeOption = {
    title: { text: '设备OEE仪表盘' },
    series: [{
      type: 'gauge',
      data: [{ value: 87.3, name: 'OEE' }],
      detail: { formatter: '{value}%' }
    }]
  }

  const trendOption = {
    title: { text: '效率趋势' },
    tooltip: { trigger: 'axis' },
    legend: { data: ['OEE', '可用率', '性能率', '质量率'] },
    xAxis: { type: 'category', data: ['周一', '周二', '周三', '周四', '周五'] },
    yAxis: { type: 'value', max: 100 },
    series: [
      { name: 'OEE', type: 'line', data: [85, 87, 86, 88, 87] },
      { name: '可用率', type: 'line', data: [92, 93, 91, 94, 93] },
      { name: '性能率', type: 'line', data: [95, 94, 96, 95, 94] },
      { name: '质量率', type: 'line', data: [98, 99, 98, 99, 98] },
    ]
  }

  return (
    <div>
      <Form layout="inline" style={{ marginBottom: 16 }}>
        <Form.Item name="date_range"><RangePicker /></Form.Item>
        <Form.Item><Button type="primary" icon={<SearchOutlined />}>查询</Button></Form.Item>
      </Form>
      <Row gutter={16}>
        <Col span={8}>
          <Card title="设备OEE">
            <ReactECharts option={oeeOption} style={{ height: 250 }} />
          </Card>
        </Col>
        <Col span={16}>
          <Card title="效率趋势">
            <ReactECharts option={trendOption} style={{ height: 250 }} />
          </Card>
        </Col>
      </Row>
    </div>
  )
}

export default EfficiencyAnalysis
