import React from 'react'
import { Card, Table, Button, Space } from 'antd'
import { DownloadOutlined } from '@ant-design/icons'

function ExportPage() {
  const columns = [
    { title: '导出类型', dataIndex: 'type', key: 'type' },
    { title: '数据范围', dataIndex: 'range', key: 'range' },
    { title: '操作', key: 'action', render: () => (
      <Space>
        <Button type="primary" size="small" icon={<DownloadOutlined />}>Excel</Button>
        <Button size="small" icon={<DownloadOutlined />}>PDF</Button>
      </Space>
    )},
  ]

  const dataSource = [
    { key: '1', type: '报工数据', range: '全量/筛选' },
    { key: '2', type: '设备数据', range: '全量/筛选' },
    { key: '3', type: '库存数据', range: '全量/筛选' },
    { key: '4', type: '分析报表', range: '按时间范围' },
  ]

  return (
    <Card title="数据导出">
      <Table columns={columns} dataSource={dataSource} />
    </Card>
  )
}

export default ExportPage
