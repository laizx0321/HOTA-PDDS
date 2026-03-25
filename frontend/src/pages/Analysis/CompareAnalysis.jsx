import React, { useState, useEffect } from 'react'
import { Card, Form, DatePicker, Select, Button, Spin, message } from 'antd'
import { SearchOutlined } from '@ant-design/icons'
import ReactECharts from 'echarts-for-react'
import dayjs from 'dayjs'
import { analysisApi } from '../../services/api'

const { RangePicker } = DatePicker

function CompareAnalysis() {
  const [loading, setLoading] = useState(false)
  const [data, setData] = useState([])
  const [form] = Form.useForm()

  const fetchData = async (params = {}) => {
    setLoading(true)
    try {
      const res = await analysisApi.getCompare(params)
      if (res.code === 200) {
        setData(res.data || [])
      } else {
        message.error(res.message || '获取数据失败')
      }
    } catch (error) {
      console.error('获取对比分析数据失败:', error)
      message.error('获取数据失败')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    // 默认加载最近7天数据
    const dateTo = dayjs().format('YYYY-MM-DD')
    const dateFrom = dayjs().subtract(6, 'day').format('YYYY-MM-DD')
    fetchData({ date_from: dateFrom, date_to: dateTo, compare_by: 'line' })
  }, [])

  const handleSearch = (values) => {
    const params = {}
    if (values.date_range && values.date_range.length === 2) {
      params.date_from = values.date_range[0].format('YYYY-MM-DD')
      params.date_to = values.date_range[1].format('YYYY-MM-DD')
    }
    if (values.compare_by) {
      params.compare_by = values.compare_by
    }
    fetchData(params)
  }

  const compareOption = {
    title: { text: '多维对比分析' },
    tooltip: { trigger: 'axis' },
    legend: { data: data.map(item => item.name) },
    xAxis: { type: 'category', data: ['产量', 'OEE', '完成率', '良品率'] },
    yAxis: { type: 'value' },
    series: data.map(item => ({
      name: item.name,
      type: 'bar',
      data: [
        item.total_qty,
        item.oee,
        item.completion_rate,
        100 - item.defect_rate
      ]
    }))
  }

  return (
    <div>
      <Form form={form} layout="inline" style={{ marginBottom: 16 }} onFinish={handleSearch} initialValues={{ compare_by: 'line' }}>
        <Form.Item name="date_range">
          <RangePicker />
        </Form.Item>
        <Form.Item name="compare_by">
          <Select placeholder="对比维度" style={{ width: 120 }} options={[
            { label: '按产线', value: 'line' },
            { label: '按车间', value: 'workshop' },
          ]} />
        </Form.Item>
        <Form.Item>
          <Button type="primary" icon={<SearchOutlined />} htmlType="submit">查询</Button>
        </Form.Item>
      </Form>

      <Spin spinning={loading}>
        <Card title="对比分析">
          <ReactECharts option={compareOption} style={{ height: 400 }} />
        </Card>
      </Spin>
    </div>
  )
}

export default CompareAnalysis
