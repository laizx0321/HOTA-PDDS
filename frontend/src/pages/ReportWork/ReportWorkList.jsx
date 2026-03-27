import React, { useState, useEffect } from 'react'
import { Table, Card, Form, Input, DatePicker, Select, Button, Space, message } from 'antd'
import { SearchOutlined, ReloadOutlined, DownloadOutlined } from '@ant-design/icons'
import { reportWorkApi, basicsApi } from '../../services/api'
import usePagination from '../../utils/usePagination'

const { RangePicker } = DatePicker

function ReportWorkList() {
  const [loading, setLoading] = useState(false)
  const [data, setData] = useState([])
  const [workshops, setWorkshops] = useState([])
  const [form] = Form.useForm()
  const { pagination, handleTableChange, updatePagination, getPaginationParams } = usePagination({ defaultPageSize: 20 })

  // 加载车间选项
  const fetchWorkshops = async () => {
    try {
      const res = await basicsApi.getWorkshops()
      if (res?.data) {
        setWorkshops(res.data)
      }
    } catch (error) {
      // 静默失败，车间选项为空不影响主功能
    }
  }

  // 加载报工列表
  const fetchData = async (params = {}) => {
    setLoading(true)
    try {
      const res = await reportWorkApi.getList(params)
      if (res?.data) {
        setData(res.data.results || [])
        updatePagination({ current: res.data.current_page || 1, total: res.data.count || 0 })
      }
    } catch (error) {
      message.error('获取报工数据失败')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchWorkshops()
    fetchData({ page: 1, page_size: 20 })
  }, [])

  // 查询
  const handleSearch = (values) => {
    const params = { page: 1, page_size: pagination.pageSize }
    if (values.date_range) {
      params.start_date = values.date_range[0]?.format('YYYY-MM-DD')
      params.end_date = values.date_range[1]?.format('YYYY-MM-DD')
    }
    if (values.workshop) params.workshop = values.workshop
    if (values.line_code) params.line_code = values.line_code
    if (values.order_no) params.order_no = values.order_no
    fetchData(params)
  }

  // 重置
  const handleReset = () => {
    form.resetFields()
    fetchData({ page: 1, page_size: pagination.pageSize })
  }

  // 分页变化
  const onTableChange = (pag, filters, sorter) => {
    const values = form.getFieldsValue()
    const { page, page_size } = handleTableChange(pag)
    const params = { page, page_size }
    if (values.date_range) {
      params.start_date = values.date_range[0]?.format('YYYY-MM-DD')
      params.end_date = values.date_range[1]?.format('YYYY-MM-DD')
    }
    if (values.workshop) params.workshop = values.workshop
    if (values.line_code) params.line_code = values.line_code
    if (values.order_no) params.order_no = values.order_no
    fetchData(params)
  }

  // 导出
  const handleExport = async () => {
    try {
      const values = form.getFieldsValue()
      const params = {}
      if (values.date_range) {
        params.start_date = values.date_range[0]?.format('YYYY-MM-DD')
        params.end_date = values.date_range[1]?.format('YYYY-MM-DD')
      }
      if (values.workshop) params.workshop = values.workshop
      if (values.line_code) params.line_code = values.line_code
      if (values.order_no) params.order_no = values.order_no
      const res = await reportWorkApi.export(params)
      // 处理blob下载
      const blob = new Blob([res], {
        type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
      })
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = '报工数据.xlsx'
      a.click()
      window.URL.revokeObjectURL(url)
      message.success('导出成功')
    } catch (error) {
      message.error('导出失败')
    }
  }

  const columns = [
    { title: '工单号', dataIndex: 'order_no', key: 'order_no', width: 120 },
    { title: '产品名称', dataIndex: 'product_name', key: 'product_name', width: 150 },
    { title: '工序', dataIndex: 'process_name', key: 'process_name', width: 100 },
    { title: '车间', dataIndex: 'workshop', key: 'workshop', width: 80 },
    { title: '产线', dataIndex: 'line_code', key: 'line_code', width: 80 },
    { title: '计划量', dataIndex: 'plan_qty', key: 'plan_qty', width: 80 },
    { title: '实际量', dataIndex: 'actual_qty', key: 'actual_qty', width: 80 },
    {
      title: '完成率',
      dataIndex: 'completion_rate',
      key: 'completion_rate',
      width: 80,
      render: (val) => `${val}%`,
    },
    {
      title: '不良率',
      dataIndex: 'defect_rate',
      key: 'defect_rate',
      width: 80,
      render: (val) => `${val}%`,
    },
    { title: '操作员', dataIndex: 'operator_name', key: 'operator_name', width: 80 },
    { title: '报工日期', dataIndex: 'report_date', key: 'report_date', width: 100 },
    {
      title: '操作',
      key: 'action',
      width: 80,
      render: (_, record) => <a onClick={() => message.info(`工单 ${record.order_no} 详情待实现`)}>详情</a>,
    },
  ]

  return (
    <Card title="报工列表">
      <Form form={form} layout="inline" onFinish={handleSearch} style={{ marginBottom: 16 }}>
        <Form.Item name="date_range">
          <RangePicker />
        </Form.Item>
        <Form.Item name="workshop">
          <Select placeholder="选择车间" style={{ width: 120 }} allowClear>
            {workshops.map((w) => (
              <Select.Option key={w.code || w.id} value={w.code || w.name}>
                {w.name}
              </Select.Option>
            ))}
          </Select>
        </Form.Item>
        <Form.Item name="line_code">
          <Input placeholder="产线编码" style={{ width: 120 }} />
        </Form.Item>
        <Form.Item name="order_no">
          <Input placeholder="工单号" style={{ width: 150 }} />
        </Form.Item>
        <Form.Item>
          <Space>
            <Button type="primary" icon={<SearchOutlined />} htmlType="submit">
              查询
            </Button>
            <Button icon={<ReloadOutlined />} onClick={handleReset}>
              重置
            </Button>
            <Button icon={<DownloadOutlined />} onClick={handleExport}>
              导出
            </Button>
          </Space>
        </Form.Item>
      </Form>
      <Table
        columns={columns}
        dataSource={data}
        loading={loading}
        rowKey="id"
        pagination={{
          current: pagination.current,
          pageSize: pagination.pageSize,
          total: pagination.total,
          showSizeChanger: true,
          showTotal: (total) => `共 ${total} 条`,
        }}
        onChange={onTableChange}
        scroll={{ x: 1200 }}
      />
    </Card>
  )
}

export default ReportWorkList
