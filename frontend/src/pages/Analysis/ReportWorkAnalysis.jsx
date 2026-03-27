import React, { useState, useEffect } from 'react'
import { Card, Form, DatePicker, Select, Button, Space, Spin, message, Row, Col, Statistic } from 'antd'
import { SearchOutlined, ArrowUpOutlined, ArrowDownOutlined } from '@ant-design/icons'
import ReactECharts from 'echarts-for-react'
import dayjs from 'dayjs'
import { reportWorkApi } from '../../services/api'

const { RangePicker } = DatePicker

function ReportWorkAnalysis() {
  const [loading, setLoading] = useState(false)
  const [data, setData] = useState(null)
  const [form] = Form.useForm()

  const fetchData = async (params = {}) => {
    setLoading(true)
    try {
      const res = await reportWorkApi.getAnalysis(params)
      if (res.code === 200) {
        setData(res.data)
      } else {
        message.error(res.message || '获取数据失败')
      }
    } catch (error) {
      console.error('获取报工分析数据失败:', error)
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

  // 产量趋势图配置
  const trendOption = {
    title: { text: '产量趋势分析', left: 'center' },
    tooltip: { trigger: 'axis', axisPointer: { type: 'cross' } },
    legend: { data: ['计划量', '实际量', '不良量'], top: 30 },
    grid: { left: 60, right: 60, bottom: 30, top: 80 },
    xAxis: { 
      type: 'category', 
      data: data?.trend?.map(item => item.date) || [],
      axisLabel: { rotate: 45 }
    },
    yAxis: [
      { type: 'value', name: '产量', position: 'left' },
      { type: 'value', name: '不良量', position: 'right' }
    ],
    series: [
      { 
        name: '计划量', 
        data: data?.trend?.map(item => item.plan_qty) || [], 
        type: 'line', 
        smooth: true,
        itemStyle: { color: '#1890ff' }
      },
      { 
        name: '实际量', 
        data: data?.trend?.map(item => item.actual_qty) || [], 
        type: 'line', 
        smooth: true,
        itemStyle: { color: '#52c41a' }
      },
      { 
        name: '不良量', 
        data: data?.trend?.map(item => item.defect_qty) || [], 
        type: 'bar',
        yAxisIndex: 1,
        itemStyle: { color: '#ff4d4f' }
      }
    ]
  }

  // 完成率趋势图配置
  const completionRateOption = {
    title: { text: '完成率趋势', left: 'center' },
    tooltip: { trigger: 'axis', formatter: '{b}: {c}%' },
    grid: { left: 60, right: 60, bottom: 30, top: 60 },
    xAxis: { 
      type: 'category', 
      data: data?.trend?.map(item => item.date) || [],
      axisLabel: { rotate: 45 }
    },
    yAxis: { type: 'value', name: '完成率(%)', min: 0, max: 120 },
    series: [{
      data: data?.trend?.map(item => item.completion_rate) || [],
      type: 'line',
      smooth: true,
      markLine: { data: [{ yAxis: 100, label: { formatter: '100%' } }] },
      areaStyle: { opacity: 0.3 },
      itemStyle: { color: '#1890ff' }
    }]
  }

  // 车间产量对比图配置
  const workshopOption = {
    title: { text: '车间产量对比', left: 'center' },
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    legend: { data: ['计划量', '实际量'], top: 30 },
    grid: { left: 60, right: 60, bottom: 30, top: 80 },
    xAxis: { 
      type: 'category', 
      data: data?.by_workshop?.map(item => `车间${item.workshop}`) || []
    },
    yAxis: { type: 'value', name: '产量' },
    series: [
      { 
        name: '计划量', 
        data: data?.by_workshop?.map(item => item.plan_qty) || [], 
        type: 'bar',
        itemStyle: { color: '#1890ff' }
      },
      { 
        name: '实际量', 
        data: data?.by_workshop?.map(item => item.actual_qty) || [], 
        type: 'bar',
        itemStyle: { color: '#52c41a' }
      }
    ]
  }

  // 车间完成率对比图配置
  const workshopCompletionOption = {
    title: { text: '车间完成率对比', left: 'center' },
    tooltip: { trigger: 'axis', formatter: '{b}: {c}%' },
    grid: { left: 60, right: 60, bottom: 30, top: 60 },
    xAxis: { 
      type: 'category', 
      data: data?.by_workshop?.map(item => `车间${item.workshop}`) || []
    },
    yAxis: { type: 'value', name: '完成率(%)', min: 0, max: 120 },
    series: [{
      data: data?.by_workshop?.map(item => item.completion_rate) || [],
      type: 'bar',
      markLine: { data: [{ yAxis: 100, label: { formatter: '100%' } }] },
      itemStyle: {
        color: function(params) {
          return params.value >= 100 ? '#52c41a' : params.value >= 80 ? '#faad14' : '#ff4d4f'
        }
      }
    }]
  }

  // 不良率趋势图配置
  const defectRateOption = {
    title: { text: '不良率趋势', left: 'center' },
    tooltip: { trigger: 'axis', formatter: '{b}: {c}%' },
    grid: { left: 60, right: 60, bottom: 30, top: 60 },
    xAxis: { 
      type: 'category', 
      data: data?.trend?.map(item => item.date) || [],
      axisLabel: { rotate: 45 }
    },
    yAxis: { type: 'value', name: '不良率(%)' },
    series: [{
      data: data?.trend?.map(item => item.defect_rate) || [],
      type: 'line',
      smooth: true,
      markLine: { 
        data: [{ 
          yAxis: 5, 
          label: { formatter: '5% 警戒线' },
          lineStyle: { color: '#ff4d4f' }
        }] 
      },
      areaStyle: { opacity: 0.3 },
      itemStyle: { color: '#ff4d4f' }
    }]
  }

  // 车间不良率对比图配置
  const workshopDefectOption = {
    title: { text: '车间不良率对比', left: 'center' },
    tooltip: { trigger: 'axis', formatter: '{b}: {c}%' },
    grid: { left: 60, right: 60, bottom: 30, top: 60 },
    xAxis: { 
      type: 'category', 
      data: data?.by_workshop?.map(item => `车间${item.workshop}`) || []
    },
    yAxis: { type: 'value', name: '不良率(%)' },
    series: [{
      data: data?.by_workshop?.map(item => item.defect_rate) || [],
      type: 'bar',
      markLine: { 
        data: [{ 
          yAxis: 5, 
          label: { formatter: '5% 警戒线' },
          lineStyle: { color: '#ff4d4f' }
        }] 
      },
      itemStyle: {
        color: function(params) {
          return params.value <= 3 ? '#52c41a' : params.value <= 5 ? '#faad14' : '#ff4d4f'
        }
      }
    }]
  }

  // 产品产量Top10配置
  const productOption = {
    title: { text: '产品产量排名 (Top 10)', left: 'center' },
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    grid: { left: 150, right: 60, bottom: 30, top: 60 },
    xAxis: { type: 'value', name: '产量' },
    yAxis: { 
      type: 'category', 
      data: data?.by_product?.slice(0, 10).map(item => item.product_name?.substring(0, 15)) || [],
      inverse: true
    },
    series: [{
      data: data?.by_product?.slice(0, 10).map(item => item.actual_qty) || [],
      type: 'bar',
      itemStyle: { color: '#1890ff' },
      label: { show: true, position: 'right' }
    }]
  }

  // 产线效率雷达图配置
  const radarOption = {
    title: { text: '产线效率雷达图', left: 'center' },
    tooltip: {},
    radar: {
      indicator: data?.by_line?.map(item => ({ 
        name: item.line_code || '未知', 
        max: 100 
      })) || []
    },
    series: [{
      type: 'radar',
      data: [{
        value: data?.by_line?.map(item => item.completion_rate) || [],
        name: '完成率(%)'
      }]
    }]
  }

  return (
    <div>
      <Form form={form} layout="inline" style={{ marginBottom: 16 }} onFinish={handleSearch}>
        <Form.Item name="date_range" initialValue={[dayjs().subtract(6, 'day'), dayjs()]}>
          <RangePicker />
        </Form.Item>
        <Form.Item>
          <Button type="primary" icon={<SearchOutlined />} htmlType="submit">查询</Button>
        </Form.Item>
      </Form>

      {/* 概览指标卡片 */}
      {data?.summary && (
        <Row gutter={16} style={{ marginBottom: 16 }}>
          <Col span={4}>
            <Card>
              <Statistic 
                title="总报工数" 
                value={data.summary.total_records} 
                suffix="条"
              />
            </Card>
          </Col>
          <Col span={5}>
            <Card>
              <Statistic 
                title="总计划量" 
                value={data.summary.total_plan_qty} 
                precision={0}
              />
            </Card>
          </Col>
          <Col span={5}>
            <Card>
              <Statistic 
                title="总实际量" 
                value={data.summary.total_actual_qty} 
                precision={0}
                valueStyle={{ color: '#1890ff' }}
              />
            </Card>
          </Col>
          <Col span={5}>
            <Card>
              <Statistic 
                title="计划完成率" 
                value={data.summary.completion_rate} 
                precision={2}
                suffix="%"
                valueStyle={{ color: data.summary.completion_rate >= 90 ? '#52c41a' : '#faad14' }}
                prefix={data.summary.completion_rate >= 100 ? <ArrowUpOutlined /> : <ArrowDownOutlined />}
              />
            </Card>
          </Col>
          <Col span={5}>
            <Card>
              <Statistic 
                title="总不良数" 
                value={data.summary.total_defect_qty} 
                precision={0}
                valueStyle={{ color: '#ff4d4f' }}
              />
            </Card>
          </Col>
        </Row>
      )}

      <Spin spinning={loading}>
        {/* 第一行：产量趋势和完成率趋势 */}
        <Row gutter={16} style={{ marginBottom: 16 }}>
          <Col span={12}>
            <Card>
              <ReactECharts option={trendOption} style={{ height: 350 }} />
            </Card>
          </Col>
          <Col span={12}>
            <Card>
              <ReactECharts option={completionRateOption} style={{ height: 350 }} />
            </Card>
          </Col>
        </Row>

        {/* 第二行：车间产量对比和完成率对比 */}
        <Row gutter={16} style={{ marginBottom: 16 }}>
          <Col span={12}>
            <Card>
              <ReactECharts option={workshopOption} style={{ height: 350 }} />
            </Card>
          </Col>
          <Col span={12}>
            <Card>
              <ReactECharts option={workshopCompletionOption} style={{ height: 350 }} />
            </Card>
          </Col>
        </Row>

        {/* 第三行：不良率趋势和车间不良率对比 */}
        <Row gutter={16} style={{ marginBottom: 16 }}>
          <Col span={12}>
            <Card>
              <ReactECharts option={defectRateOption} style={{ height: 350 }} />
            </Card>
          </Col>
          <Col span={12}>
            <Card>
              <ReactECharts option={workshopDefectOption} style={{ height: 350 }} />
            </Card>
          </Col>
        </Row>

        {/* 第四行：产品排名和产线雷达图 */}
        <Row gutter={16}>
          <Col span={12}>
            <Card>
              <ReactECharts option={productOption} style={{ height: 350 }} />
            </Card>
          </Col>
          <Col span={12}>
            <Card>
              <ReactECharts option={radarOption} style={{ height: 350 }} />
            </Card>
          </Col>
        </Row>
      </Spin>
    </div>
  )
}

export default ReportWorkAnalysis
