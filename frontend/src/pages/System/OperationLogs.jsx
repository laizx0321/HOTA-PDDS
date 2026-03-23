import React from 'react'
import { Table, Card, Form, DatePicker, Select, Input, Button, Space, Tag } from 'antd'
import { SearchOutlined, ReloadOutlined } from '@ant-design/icons'

const { RangePicker } = DatePicker

function OperationLogs() {
  const columns = [
    { title: '操作用户', dataIndex: 'username', key: 'username' },
    { title: '操作类型', dataIndex: 'action', key: 'action' },
    { title: '操作模块', dataIndex: 'module', key: 'module' },
    { title: '操作详情', dataIndex: 'detail', key: 'detail', ellipsis: true },
    { title: 'IP地址', dataIndex: 'ip', key: 'ip' },
    { title: '状态', dataIndex: 'status', key: 'status', render: (s) => (
      <Tag color={s ? 'green' : 'red'}>{s ? '成功' : '失败'}</Tag>
    )},
    { title: '操作时间', dataIndex: 'created_at', key: 'created_at' },
  ]

  return (
    <Card title="操作日志">
      <Form layout="inline" style={{ marginBottom: 16 }}>
        <Form.Item name="date_range"><RangePicker /></Form.Item>
        <Form.Item name="user"><Input placeholder="用户名" /></Form.Item>
        <Form.Item name="action">
          <Select placeholder="操作类型" style={{ width: 120 }} options={[
            { label: '登录', value: 'login' },
            { label: '查询', value: 'query' },
            { label: '导出', value: 'export' },
            { label: '配置', value: 'config' },
          ]} />
        </Form.Item>
        <Form.Item>
          <Space>
            <Button type="primary" icon={<SearchOutlined />}>查询</Button>
            <Button icon={<ReloadOutlined />}>重置</Button>
          </Space>
        </Form.Item>
      </Form>
      <Table columns={columns} dataSource={[]} rowKey="id" />
    </Card>
  )
}

export default OperationLogs
