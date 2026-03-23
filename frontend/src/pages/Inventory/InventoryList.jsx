import React from 'react'
import { Table, Card, Form, Select, Input, Button, Space, Tag } from 'antd'
import { SearchOutlined, ReloadOutlined, DownloadOutlined } from '@ant-design/icons'

function InventoryList() {
  const columns = [
    { title: '物料编码', dataIndex: 'material_code', key: 'material_code' },
    { title: '物料名称', dataIndex: 'material_name', key: 'material_name' },
    { title: '类型', dataIndex: 'material_type', key: 'material_type' },
    { title: '仓库', dataIndex: 'warehouse', key: 'warehouse' },
    { title: '库位', dataIndex: 'location', key: 'location' },
    { title: '数量', dataIndex: 'quantity', key: 'quantity' },
    { title: '单位', dataIndex: 'unit', key: 'unit' },
    { title: '预警状态', dataIndex: 'alert_status', key: 'alert_status', render: (status) => {
      const colorMap = { normal: 'green', low: 'red', high: 'orange' }
      const textMap = { normal: '正常', low: '低库存', high: '超储' }
      return <Tag color={colorMap[status]}>{textMap[status]}</Tag>
    }},
  ]

  return (
    <Card title="库存列表">
      <Form layout="inline" style={{ marginBottom: 16 }}>
        <Form.Item name="warehouse"><Select placeholder="选择仓库" style={{ width: 120 }} /></Form.Item>
        <Form.Item name="material_type"><Select placeholder="物料类型" style={{ width: 120 }} /></Form.Item>
        <Form.Item name="material_code"><Input placeholder="物料编码" /></Form.Item>
        <Form.Item name="alert_status"><Select placeholder="预警状态" style={{ width: 120 }} /></Form.Item>
        <Form.Item>
          <Space>
            <Button type="primary" icon={<SearchOutlined />}>查询</Button>
            <Button icon={<ReloadOutlined />}>重置</Button>
            <Button icon={<DownloadOutlined />}>导出</Button>
          </Space>
        </Form.Item>
      </Form>
      <Table columns={columns} dataSource={[]} rowKey="id" />
    </Card>
  )
}

export default InventoryList
