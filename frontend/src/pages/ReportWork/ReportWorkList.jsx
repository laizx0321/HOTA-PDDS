import React, { useState } from 'react'
import { Table, Card, Form, Input, DatePicker, Select, Button, Space } from 'antd'
import { SearchOutlined, ReloadOutlined, DownloadOutlined } from '@ant-design/icons'

const { RangePicker } = DatePicker

function ReportWorkList() {
  const [loading, setLoading] = useState(false)

  const columns = [
    { title: '工单号', dataIndex: 'order_no', key: 'order_no' },
    { title: '产品名称', dataIndex: 'product_name', key: 'product_name' },
    { title: '工序', dataIndex: 'process_name', key: 'process_name' },
    { title: '车间', dataIndex: 'workshop', key: 'workshop' },
    { title: '产线', dataIndex: 'line_code', key: 'line_code' },
    { title: '计划量', dataIndex: 'plan_qty', key: 'plan_qty' },
    { title: '实际量', dataIndex: 'actual_qty', key: 'actual_qty' },
    { title: '完成率', dataIndex: 'completion_rate', key: 'completion_rate', render: (val) => `${val}%` },
    { title: '报工日期', dataIndex: 'report_date', key: 'report_date' },
    { title: '操作', key: 'action', render: () => <a>详情</a> },
  ]

  return (
    <Card title="报工列表">
      <Form layout="inline" style={{ marginBottom: 16 }}>
        <Form.Item name="date_range"><RangePicker /></Form.Item>
        <Form.Item name="workshop"><Select placeholder="选择车间" style={{ width: 120 }} /></Form.Item>
        <Form.Item name="line"><Select placeholder="选择产线" style={{ width: 120 }} /></Form.Item>
        <Form.Item name="order_no"><Input placeholder="工单号" /></Form.Item>
        <Form.Item>
          <Space>
            <Button type="primary" icon={<SearchOutlined />}>查询</Button>
            <Button icon={<ReloadOutlined />}>重置</Button>
            <Button icon={<DownloadOutlined />}>导出</Button>
          </Space>
        </Form.Item>
      </Form>
      <Table columns={columns} dataSource={[]} loading={loading} rowKey="id" />
    </Card>
  )
}

export default ReportWorkList
