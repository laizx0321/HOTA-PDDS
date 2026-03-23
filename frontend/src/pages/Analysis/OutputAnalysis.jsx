import React from 'react'
import { Card, Form, DatePicker, Select, Button, Space } from 'antd'
import { SearchOutlined } from '@ant-design/icons'
import ReactECharts from 'echarts-for-react'

const { RangePicker } = DatePicker

function OutputAnalysis() {
  const trendOption = {
    title: { text: '产量趋势分析' },
    tooltip: { trigger: 'axis' },
    xAxis: { type: 'category', data: ['1月', '2月', '3月', '4月', '5月', '6月'] },
    yAxis: { type: 'value', name: '产量' },
    series: [{ data: [12000, 13500, 14200, 13800, 15600, 16200], type: 'line', smooth: true }]
  }

  const byLineOption = {
    title: { text: '按产线分布' },
    tooltip: { trigger: 'axis' },
    xAxis: { type: 'category', data: ['产线A', '产线B', '产线C', '产线D'] },
    yAxis: { type: 'value' },
    series: [{ data: [3200, 2800, 2500, 2100], type: 'bar' }]
  }

  return (
    <div>
      <Form layout="inline" style={{ marginBottom: 16 }}>
        <Form.Item name="date_range"><RangePicker /></Form.Item>
        <Form.Item name="group_by">
          <Select placeholder="时间粒度" style={{ width: 120 }} options={[
            { label: '按日', value: 'day' },
            { label: '按周', value: 'week' },
            { label: '按月', value: 'month' },
          ]} />
        </Form.Item>
        <Form.Item><Button type="primary" icon={<SearchOutlined />}>查询</Button></Form.Item>
      </Form>
      <Card title="产量趋势" style={{ marginBottom: 16 }}>
        <ReactECharts option={trendOption} style={{ height: 300 }} />
      </Card>
      <Card title="按产线分布">
        <ReactECharts option={byLineOption} style={{ height: 300 }} />
      </Card>
    </div>
  )
}

export default OutputAnalysis
