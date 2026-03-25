import React, { useState, useEffect } from 'react'
import { Card, Row, Col, Form, DatePicker, Button, Table, Spin, message } from 'antd'
import { SearchOutlined } from '@ant-design/icons'
import ReactECharts from 'echarts-for-react'
import dayjs from 'dayjs'
import { analysisApi } from '../../services/api'

const { RangePicker } = DatePicker

function ExceptionAnalysis() {
  const [loading, setLoading] = useState(false)
  const [data, setData] = useState(null)
  const [form] = Form.useForm()

  const fetchData = async (params = {}) => {
    setLoading(true)
    try {
      const res = await analysisApi.getException(params)
      if (res.code === 200) {
        setData(res.data)
      } else {
        message.error(res.message || '获取数据失败')
      }
    } catch (error) {
      console.error('获取异常分析数据失败:', error)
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

  const pieOption = {
    title: { text: '异常类型分布' },
    tooltip: { trigger: 'item' },
    series: [{
      type: 'pie',
      radius: '60%',
      data: data?.distribution?.map(item => ({
        value: item.count,
        name: item.type
      })) || []
    }]
  }

  const columns = [
    { title: '产品编码', dataIndex: 'product_code', key: 'product_code', width: 120 },
    { title: '产品名称', dataIndex: 'product_name', key: 'product_name', ellipsis: true },
    { title: '实际量', dataIndex: 'total_actual', key: 'total_actual', width: 100, 
      render: (val) => val?.toLocaleString() },
    { title: '不良量', dataIndex: 'total_defect', key: 'total_defect', width: 100,
      render: (val) => val?.toLocaleString() },
    { title: '不良率', dataIndex: 'defect_rate', key: 'defect_rate', width: 100,
      render: (val) => `${val}%` },
  ]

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
        <Row gutter={16}>
          <Col span={12}>
            <Card title="异常类型分布">
              <ReactECharts option={pieOption} style={{ height: 300 }} />
            </Card>
          </Col>
          <Col span={12}>
            <Card title="不良率排名（Top 20）">
              <Table 
                columns={columns} 
                dataSource={data?.ranking || []} 
                rowKey="product_code"
                size="small" 
                pagination={false}
                scroll={{ y: 260 }}
              />
            </Card>
          </Col>
        </Row>
      </Spin>
    </div>
  )
}

export default ExceptionAnalysis
