import React from 'react'
import { Card, Row, Col, Form, DatePicker, Button, Table } from 'antd'
import { SearchOutlined } from '@ant-design/icons'
import ReactECharts from 'echarts-for-react'

const { RangePicker } = DatePicker

function ExceptionAnalysis() {
  const pieOption = {
    title: { text: '异常类型分布' },
    tooltip: { trigger: 'item' },
    series: [{
      type: 'pie',
      radius: '60%',
      data: [
        { value: 35, name: '设备故障' },
        { value: 25, name: '物料短缺' },
        { value: 20, name: '质量异常' },
        { value: 15, name: '人员缺勤' },
        { value: 5, name: '其他' },
      ]
    }]
  }

  const columns = [
    { title: '异常类型', dataIndex: 'type', key: 'type' },
    { title: '发生次数', dataIndex: 'count', key: 'count' },
    { title: '影响时长(分钟)', dataIndex: 'duration', key: 'duration' },
    { title: '占比', dataIndex: 'rate', key: 'rate' },
  ]

  return (
    <div>
      <Form layout="inline" style={{ marginBottom: 16 }}>
        <Form.Item name="date_range"><RangePicker /></Form.Item>
        <Form.Item><Button type="primary" icon={<SearchOutlined />}>查询</Button></Form.Item>
      </Form>
      <Row gutter={16}>
        <Col span={12}>
          <Card title="异常类型分布">
            <ReactECharts option={pieOption} style={{ height: 300 }} />
          </Card>
        </Col>
        <Col span={12}>
          <Card title="异常排名">
            <Table columns={columns} dataSource={[]} size="small" />
          </Card>
        </Col>
      </Row>
    </div>
  )
}

export default ExceptionAnalysis
