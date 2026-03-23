import React from 'react'
import { Card, Form, DatePicker, Select, Button } from 'antd'
import { SearchOutlined } from '@ant-design/icons'
import ReactECharts from 'echarts-for-react'

const { RangePicker } = DatePicker

function CompareAnalysis() {
  const compareOption = {
    title: { text: '多维对比分析' },
    tooltip: { trigger: 'axis' },
    legend: { data: ['产线A', '产线B', '产线C'] },
    xAxis: { type: 'category', data: ['产量', 'OEE', '完成率', '良品率'] },
    yAxis: { type: 'value' },
    series: [
      { name: '产线A', type: 'bar', data: [3200, 87, 96, 98] },
      { name: '产线B', type: 'bar', data: [2800, 85, 94, 97] },
      { name: '产线C', type: 'bar', data: [2500, 82, 92, 96] },
    ]
  }

  return (
    <div>
      <Form layout="inline" style={{ marginBottom: 16 }}>
        <Form.Item name="date_range"><RangePicker /></Form.Item>
        <Form.Item name="compare_type">
          <Select placeholder="对比维度" style={{ width: 120 }} options={[
            { label: '按产线', value: 'line' },
            { label: '按车间', value: 'workshop' },
            { label: '按时间段', value: 'time' },
          ]} />
        </Form.Item>
        <Form.Item><Button type="primary" icon={<SearchOutlined />}>查询</Button></Form.Item>
      </Form>
      <Card title="对比分析">
        <ReactECharts option={compareOption} style={{ height: 400 }} />
      </Card>
    </div>
  )
}

export default CompareAnalysis
