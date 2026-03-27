import React, { useState, useEffect } from 'react'
import {
  Card, Row, Col, Button, Table, Tag, Space, message, Descriptions,
  Typography, Divider, DatePicker, Select, Form
} from 'antd'
import {
  SyncOutlined, CloudDownloadOutlined, CheckCircleOutlined,
  CloseCircleOutlined, ClockCircleOutlined, ReloadOutlined
} from '@ant-design/icons'
import { syncApi } from '../../services/api'
import usePagination from '../../utils/usePagination'

const { Title } = Typography
const { RangePicker } = DatePicker

const TASK_LABELS = {
  sync_report_work: '报工数据',
  sync_equipment: '设备数据',
  sync_inventory: '库存数据',
}

const STATUS_MAP = {
  start: { color: 'processing', text: '进行中', icon: <ClockCircleOutlined /> },
  success: { color: 'success', text: '成功', icon: <CheckCircleOutlined /> },
  fail: { color: 'error', text: '失败', icon: <CloseCircleOutlined /> },
}

function SyncManager() {
  const [statusData, setStatusData] = useState([])
  const [logs, setLogs] = useState([])
  const [loadingStatus, setLoadingStatus] = useState(false)
  const [loadingLogs, setLoadingLogs] = useState(false)
  const [syncing, setSyncing] = useState({})
  const [logForm] = Form.useForm()
  const { pagination: logsPagination, handleTableChange: handleLogsTableChange, updatePagination: updateLogsPagination } = usePagination({ defaultPageSize: 10 })

  // 加载同步状态
  const fetchStatus = async () => {
    setLoadingStatus(true)
    try {
      const res = await syncApi.getStatus()
      if (res?.data) {
        setStatusData(res.data)
      }
    } catch (error) {
      message.error('获取同步状态失败')
    } finally {
      setLoadingStatus(false)
    }
  }

  // 加载同步日志
  const fetchLogs = async (params = {}) => {
    setLoadingLogs(true)
    try {
      const res = await syncApi.getLogs(params)
      if (res?.data) {
        setLogs(res.data.results || [])
        updateLogsPagination({ current: res.data.current_page || 1, total: res.data.count || 0 })
      }
    } catch (error) {
      message.error('获取同步日志失败')
    } finally {
      setLoadingLogs(false)
    }
  }

  useEffect(() => {
    fetchStatus()
    fetchLogs({ page: 1, page_size: 10 })
  }, [])

  // 手动触发同步
  const handleSync = async (taskName) => {
    setSyncing((prev) => ({ ...prev, [taskName]: true }))
    try {
      let res
      if (taskName === 'sync_report_work') {
        res = await syncApi.syncReportWork({})
      } else if (taskName === 'sync_equipment') {
        res = await syncApi.syncEquipment({})
      } else {
        res = await syncApi.syncInventory()
      }

      if (res?.code === 200 || res?.data) {
        message.success(`${TASK_LABELS[taskName]}同步完成`)
        fetchStatus()
        fetchLogs({ page: 1, page_size: 10 })
      }
    } catch (error) {
      message.error(`${TASK_LABELS[taskName]}同步失败`)
    } finally {
      setSyncing((prev) => ({ ...prev, [taskName]: false }))
    }
  }

  // 日志筛选
  const handleLogSearch = (values) => {
    const params = { page: 1, page_size: logsPagination.pageSize }
    if (values.task_name) params.task_name = values.task_name
    if (values.status) params.status = values.status
    if (values.date_range) {
      params.start_date = values.date_range[0]?.format('YYYY-MM-DD')
      params.end_date = values.date_range[1]?.format('YYYY-MM-DD')
    }
    fetchLogs(params)
  }

  // 日志表格分页
  const onLogTableChange = (pag) => {
    const values = logForm.getFieldsValue()
    const { page, page_size } = handleLogsTableChange(pag)
    const params = { page, page_size }
    if (values.task_name) params.task_name = values.task_name
    if (values.status) params.status = values.status
    if (values.date_range) {
      params.start_date = values.date_range[0]?.format('YYYY-MM-DD')
      params.end_date = values.date_range[1]?.format('YYYY-MM-DD')
    }
    fetchLogs(params)
  }

  const logColumns = [
    {
      title: '任务',
      dataIndex: 'task_display',
      key: 'task_display',
      width: 120,
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      width: 80,
      render: (val) => {
        const info = STATUS_MAP[val] || { color: 'default', text: val }
        return <Tag color={info.color} icon={info.icon}>{info.text}</Tag>
      },
    },
    { title: '总数据量', dataIndex: 'total_count', key: 'total_count', width: 80 },
    { title: '成功', dataIndex: 'success_count', key: 'success_count', width: 60 },
    { title: '失败', dataIndex: 'fail_count', key: 'fail_count', width: 60 },
    {
      title: '耗时',
      dataIndex: 'duration',
      key: 'duration',
      width: 80,
      render: (val) => `${val}秒`,
    },
    {
      title: '错误信息',
      dataIndex: 'error_msg',
      key: 'error_msg',
      ellipsis: true,
      render: (val) => val ? <Tag color="red">{val}</Tag> : '-',
    },
    {
      title: '执行时间',
      dataIndex: 'created_at',
      key: 'created_at',
      width: 180,
    },
  ]

  return (
    <div>
      <Title level={4}>数据同步管理</Title>

      {/* 同步状态卡片 */}
      <Row gutter={16} style={{ marginBottom: 16 }}>
        {statusData.map((item) => {
          const info = STATUS_MAP[item.last_status] || {}
          return (
            <Col span={8} key={item.task_name}>
              <Card
                title={item.task_display}
                extra={
                  <Button
                    type="primary"
                    icon={<SyncOutlined spin={syncing[item.task_name]} />}
                    onClick={() => handleSync(item.task_name)}
                    loading={syncing[item.task_name]}
                    size="small"
                  >
                    立即同步
                  </Button>
                }
              >
                <Descriptions column={1} size="small">
                  <Descriptions.Item label="上次同步">
                    {item.last_run || '从未同步'}
                  </Descriptions.Item>
                  <Descriptions.Item label="同步状态">
                    {item.last_status ? (
                      <Tag color={info.color} icon={info.icon}>{info.text}</Tag>
                    ) : '-'}
                  </Descriptions.Item>
                  <Descriptions.Item label="数据量">
                    {item.last_count ?? '-'}
                  </Descriptions.Item>
                  <Descriptions.Item label="耗时">
                    {item.last_duration != null ? `${item.last_duration}秒` : '-'}
                  </Descriptions.Item>
                </Descriptions>
              </Card>
            </Col>
          )
        })}
      </Row>

      <Button
        icon={<ReloadOutlined />}
        onClick={fetchStatus}
        loading={loadingStatus}
        style={{ marginBottom: 16 }}
      >
        刷新状态
      </Button>

      <Divider />

      {/* 同步日志 */}
      <Card title="同步日志">
        <Form form={logForm} layout="inline" onFinish={handleLogSearch} style={{ marginBottom: 16 }}>
          <Form.Item name="task_name">
            <Select placeholder="选择任务" style={{ width: 150 }} allowClear>
              <Select.Option value="sync_report_work">报工同步</Select.Option>
              <Select.Option value="sync_equipment">设备同步</Select.Option>
              <Select.Option value="sync_inventory">库存同步</Select.Option>
            </Select>
          </Form.Item>
          <Form.Item name="status">
            <Select placeholder="选择状态" style={{ width: 120 }} allowClear>
              <Select.Option value="success">成功</Select.Option>
              <Select.Option value="fail">失败</Select.Option>
              <Select.Option value="start">进行中</Select.Option>
            </Select>
          </Form.Item>
          <Form.Item name="date_range">
            <RangePicker />
          </Form.Item>
          <Form.Item>
            <Button type="primary" htmlType="submit">查询</Button>
          </Form.Item>
        </Form>

        <Table
          columns={logColumns}
          dataSource={logs}
          loading={loadingLogs}
          rowKey="id"
          pagination={{
            current: logsPagination.current,
            pageSize: logsPagination.pageSize,
            total: logsPagination.total,
            showSizeChanger: true,
            showTotal: (total) => `共 ${total} 条`,
          }}
          onChange={onLogTableChange}
        />
      </Card>
    </div>
  )
}

export default SyncManager
