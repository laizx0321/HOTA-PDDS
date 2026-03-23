import React from 'react'
import { Table, Card, Tag, Button, Space } from 'antd'
import { PlayCircleOutlined, PauseCircleOutlined } from '@ant-design/icons'

function TaskManagement() {
  const columns = [
    { title: '任务名称', dataIndex: 'name', key: 'name' },
    { title: 'Celery任务名', dataIndex: 'task_name', key: 'task_name' },
    { title: '调度规则', dataIndex: 'schedule', key: 'schedule' },
    { title: '状态', dataIndex: 'is_active', key: 'is_active', render: (active) => (
      <Tag color={active ? 'green' : 'default'}>{active ? '启用' : '禁用'}</Tag>
    )},
    { title: '上次状态', dataIndex: 'last_status', key: 'last_status', render: (status) => {
      const colorMap = { SUCCESS: 'green', FAILURE: 'red', STARTED: 'blue' }
      return <Tag color={colorMap[status]}>{status}</Tag>
    }},
    { title: '上次执行时间', dataIndex: 'last_run_at', key: 'last_run_at' },
    { title: '操作', key: 'action', render: (_, record) => (
      <Space>
        <Button type="link" icon={record.is_active ? <PauseCircleOutlined /> : <PlayCircleOutlined />}>
          {record.is_active ? '禁用' : '启用'}
        </Button>
        <Button type="link">手动执行</Button>
      </Space>
    )},
  ]

  const dataSource = [
    { id: 1, name: '同步报工数据', task_name: 'tasks.sync_sap.sync_report_work', schedule: '每60秒', is_active: true, last_status: 'SUCCESS', last_run_at: '2024-01-15 14:30:00' },
    { id: 2, name: '同步设备数据', task_name: 'tasks.sync_sap.sync_equipment', schedule: '每60秒', is_active: true, last_status: 'SUCCESS', last_run_at: '2024-01-15 14:30:00' },
    { id: 3, name: '同步库存数据', task_name: 'tasks.sync_sap.sync_inventory', schedule: '每5分钟', is_active: true, last_status: 'SUCCESS', last_run_at: '2024-01-15 14:25:00' },
    { id: 4, name: '计算每日汇总', task_name: 'tasks.data_clean.calculate_daily_summary', schedule: '每天00:05', is_active: true, last_status: 'SUCCESS', last_run_at: '2024-01-15 00:05:00' },
    { id: 5, name: '清理过期数据', task_name: 'tasks.data_clean.clean_expired_data', schedule: '每天02:00', is_active: true, last_status: 'SUCCESS', last_run_at: '2024-01-15 02:00:00' },
  ]

  return (
    <Card title="定时任务管理">
      <Table columns={columns} dataSource={dataSource} rowKey="id" />
    </Card>
  )
}

export default TaskManagement
