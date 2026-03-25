import React, { useState, useEffect } from 'react'
import { Card, Form, DatePicker, Select, Button, Space, Spin, message } from 'antd'
import { SearchOutlined } from '@ant-design/icons'
import ReactECharts from 'echarts-for-react'
import dayjs from 'dayjs'
import { analysisApi } from '../../services/api'

const { RangePicker } = DatePicker

function OutputAnalysis() {
  const [loading, setLoading] = useState(false)
  const [data, setData] = useState(null)
  const [form] = Form.useForm()

  const fetchData = async (params = {}) => {
    setLoading(true)
    try {
      const res = await analysisApi.getOutput(params)
      if (res.code === 200) {
        setData(res.data)
      } else {
        message.error(res.message || '获取数据失败')
      }
    } catch (error) {
      console.error('获取产量分析数据失败:', error)
      message.error('获取数据失败')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    // 默认加载最近7天数据
    const dateTo = dayjs().format('YYYY-MM-DD')
    const dateFrom = dayjs().subtract(6, 'day').format('YYYY-MM-DD')
    fetchData({ date_from: dateFrom, date_to: dateTo })
  }, [])

  const handleSearch = (values) => {
    const params = {}
    if (values.date_range && values.date_range.length === 2) {
      params.date_from = values.date_range[0].format('YYYY-MM-DD')
      params.date_to = values.date_range[1].format('YYYY-MM-DD')
    }
    if (values.group_by) {
      params.group_by = values.group_by
    }
    fetchData(params)
  }

  const trendOption = {
    title: { text: '产量趋势分析' },
    tooltip: { trigger: 'axis' },
    legend: { data: ['计划量', '实际量', '不良量'] },
    xAxis: { 
      type: 'category', 
      data: data?.trend?.map(item => item.date) || [] 
    },
    yAxis: { type: 'value', name: '产量' },
    series: [
      { 
        name: '计划量', 
        data: data?.trend?.map(item => item.plan_qty) || [], 
        type: 'line', 
        smooth: true 
      },
      { 
        name: '实际量', 
        data: data?.trend?.map(item => item.actual_qty) || [], 
        type: 'line', 
        smooth: true 
      },
      { 
        name: '不良量', 
        data: data?.trend?.map(item => item.defect_qty) || [], 
        type: 'bar' 
      }
    ]
  }

  const byLineOption = {
    title: { text: '按产线分布' },
    tooltip: { trigger: 'axis' },
    xAxis: { 
      type: 'category', 
      data: data?.by_line?.map(item => item.line_code) || [] 
    },
    yAxis: { type: 'value' },
    series: [{ 
      data: data?.by_line?.map(item => item.total_qty) || [], 
      type: 'bar' 
    }]
  }

  return (
    <div>
      <Form form={form} layout="inline" style={{ marginBottom: 16 }} onFinish={handleSearch}>
        <Form.Item name="date_range">
          <RangePicker />
        </Form.Item>
        <Form.Item name="group_by" initialValue="day">
          <Select placeholder="时间粒度" style={{ width: 120 }} options={[
            { label: '按日', value: 'day' },
            { label: '按周', value: 'week' },
            { label: '按月', value: 'month' },
          ]} />
        </Form.Item>
        <Form.Item>
          <Button type="primary" icon={<SearchOutlined />} htmlType="submit">查询</Button>
        </Form.Item>
      </Form>

      {data?.summary && (
        <Card style={{ marginBottom: 16 }}>
          <Space size="large">
            <div>
              <div style={{ color: '#666', fontSize: 14 }}>总计划量</div>
              <div style={{ fontSize: 24, fontWeight: 'bold' }}>{data.summary.total_plan?.toLocaleString()}</div>
            </div>
            <div>
              <div style={{ color: '#666', fontSize: 14 }}>总实际量</div>
              <div style={{ fontSize: 24, fontWeight: 'bold', color: '#1890ff' }}>{data.summary.total_actual?.toLocaleString()}</div>
            </div>
            <div>
              <div style={{ color: '#666', fontSize: 14 }}>完成率</div>
              <div style={{ fontSize: 24, fontWeight: 'bold', color: data.summary.completion_rate >= 90 ? '#52c41a' : '#faad14' }}>
                {data.summary.completion_rate}%
              </div>
            </div>
          </Space>
        </Card>
      )}

      <Spin spinning={loading}>
        <Card title="产量趋势" style={{ marginBottom: 16 }}>
          <ReactECharts option={trendOption} style={{ height: 300 }} />
        </Card>
        <Card title="按产线分布">
          <ReactECharts option={byLineOption} style={{ height: 300 }} />
        </Card>
      </Spin>
    </div>
  )
}

export default OutputAnalysis
