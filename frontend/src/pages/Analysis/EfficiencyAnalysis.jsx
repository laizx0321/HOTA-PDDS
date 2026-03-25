import React, { useState, useEffect } from 'react'
import { Card, Row, Col, Form, DatePicker, Button, Spin, message, Space, Statistic } from 'antd'
import { SearchOutlined } from '@ant-design/icons'
import ReactECharts from 'echarts-for-react'
import dayjs from 'dayjs'
import { analysisApi } from '../../services/api'

const { RangePicker } = DatePicker

function EfficiencyAnalysis() {
  const [loading, setLoading] = useState(false)
  const [data, setData] = useState(null)
  const [form] = Form.useForm()

  const fetchData = async (params = {}) => {
    setLoading(true)
    try {
      const res = await analysisApi.getEfficiency(params)
      if (res.code === 200) {
        setData(res.data)
      } else {
        message.error(res.message || '获取数据失败')
      }
    } catch (error) {
      console.error('获取效率分析数据失败:', error)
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
    fetchData(params)
  }

  const oeeOption = {
    title: { text: '设备OEE仪表盘' },
    series: [{
      type: 'gauge',
      data: [{ value: data?.oee || 0, name: 'OEE' }],
      detail: { formatter: '{value}%' },
      axisLine: {
        lineStyle: {
          width: 20,
          color: [
            [0.6, '#ff4d4f'],
            [0.8, '#faad14'],
            [1, '#52c41a']
          ]
        }
      }
    }]
  }

  const trendOption = {
    title: { text: '效率趋势' },
    tooltip: { trigger: 'axis' },
    legend: { data: ['OEE', '完成率', '质量率'] },
    xAxis: { 
      type: 'category', 
      data: data?.trend?.map(item => item.date) || [] 
    },
    yAxis: { type: 'value', max: 100 },
    series: [
      { 
        name: 'OEE', 
        type: 'line', 
        data: data?.trend?.map(item => item.oee) || [], 
        smooth: true 
      },
      { 
        name: '完成率', 
        type: 'line', 
        data: data?.trend?.map(item => item.completion_rate) || [], 
        smooth: true 
      },
      { 
        name: '质量率', 
        type: 'line', 
        data: data?.trend?.map(item => item.quality_rate) || [], 
        smooth: true 
      }
    ]
  }

  return (
    <div>
      <Form form={form} layout="inline" style={{ marginBottom: 16 }} onFinish={handleSearch}>
        <Form.Item name="date_range">
          <RangePicker />
        </Form.Item>
        <Form.Item>
          <Button type="primary" icon={<SearchOutlined />} htmlType="submit">查询</Button>
        </Form.Item>
      </Form>

      <Spin spinning={loading}>
        <Row gutter={16} style={{ marginBottom: 16 }}>
          <Col span={8}>
            <Card>
              <Statistic 
                title="整体OEE" 
                value={data?.oee || 0} 
                suffix="%" 
                valueStyle={{ color: data?.oee >= 80 ? '#52c41a' : data?.oee >= 60 ? '#faad14' : '#ff4d4f' }}
              />
            </Card>
          </Col>
          <Col span={8}>
            <Card>
              <Statistic 
                title="完成率" 
                value={data?.completion_rate || 0} 
                suffix="%" 
                valueStyle={{ color: data?.completion_rate >= 90 ? '#52c41a' : '#faad14' }}
              />
            </Card>
          </Col>
          <Col span={8}>
            <Card>
              <Statistic 
                title="质量率" 
                value={data?.quality_rate || 0} 
                suffix="%" 
                valueStyle={{ color: data?.quality_rate >= 98 ? '#52c41a' : '#faad14' }}
              />
            </Card>
          </Col>
        </Row>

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
      </Spin>
    </div>
  )
}

export default EfficiencyAnalysis
