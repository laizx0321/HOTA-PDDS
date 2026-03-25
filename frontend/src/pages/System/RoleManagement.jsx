import React, { useState, useEffect } from 'react'
import { Table, Card, Button, Space, Modal, Form, Input, Checkbox, message, Popconfirm } from 'antd'
import { PlusOutlined, EditOutlined, DeleteOutlined } from '@ant-design/icons'
import { systemApi } from '../../services/api'

function RoleManagement() {
  const [loading, setLoading] = useState(false)
  const [data, setData] = useState([])
  const [modalVisible, setModalVisible] = useState(false)
  const [editingId, setEditingId] = useState(null)
  const [form] = Form.useForm()

  const permissions = [
    { label: '查看报工数据', value: 'report_work:read' },
    { label: '导出报工数据', value: 'report_work:export' },
    { label: '查看设备数据', value: 'equipment:read' },
    { label: '查看库存数据', value: 'inventory:read' },
    { label: '查看分析数据', value: 'analysis:read' },
    { label: '用户管理', value: 'system:users' },
    { label: '系统配置', value: 'system:config' },
  ]

  const columns = [
    { title: '角色名称', dataIndex: 'name', key: 'name' },
    { title: '角色编码', dataIndex: 'code', key: 'code' },
    { title: '描述', dataIndex: 'description', key: 'description' },
    { title: '状态', dataIndex: 'status', key: 'status', render: (s) => s ? '启用' : '禁用' },
    { title: '操作', key: 'action', render: (_, record) => (
      <Space>
        <Button type="link" icon={<EditOutlined />} onClick={() => handleEdit(record)}>编辑</Button>
        <Popconfirm title="确定删除该角色？" onConfirm={() => handleDelete(record.id)}>
          <Button type="link" danger icon={<DeleteOutlined />}>删除</Button>
        </Popconfirm>
      </Space>
    )},
  ]

  const fetchData = async () => {
    setLoading(true)
    try {
      const res = await systemApi.getRoles()
      if (res?.code === 200) {
        setData(res.data || [])
      }
    } catch (error) {
      message.error('获取角色列表失败')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchData()
  }, [])

  const handleAdd = () => {
    setEditingId(null)
    form.resetFields()
    setModalVisible(true)
  }

  const handleEdit = async (record) => {
    setEditingId(record.id)
    try {
      const res = await systemApi.getRoleDetail(record.id)
      if (res?.code === 200) {
        form.setFieldsValue(res.data)
        setModalVisible(true)
      }
    } catch (error) {
      message.error('获取角色详情失败')
    }
  }

  const handleSave = async () => {
    try {
      const values = await form.validateFields()
      let res
      if (editingId) {
        res = await systemApi.updateRole(editingId, values)
      } else {
        res = await systemApi.createRole(values)
      }
      if (res?.code === 200 || res?.code === 201) {
        message.success(editingId ? '更新成功' : '创建成功')
        setModalVisible(false)
        fetchData()
      } else {
        message.error(res?.message || '保存失败')
      }
    } catch (error) {
      message.error('保存失败')
    }
  }

  const handleDelete = async (id) => {
    try {
      const res = await systemApi.deleteRole(id)
      if (res?.code === 200) {
        message.success('删除成功')
        fetchData()
      } else {
        message.error(res?.message || '删除失败')
      }
    } catch (error) {
      message.error('删除失败')
    }
  }

  return (
    <Card title="角色管理" extra={<Button type="primary" icon={<PlusOutlined />} onClick={handleAdd}>新增角色</Button>}>
      <Table columns={columns} dataSource={data} rowKey="id" loading={loading} />
      <Modal 
        title={editingId ? '编辑角色' : '新增角色'} 
        open={modalVisible} 
        onOk={handleSave} 
        onCancel={() => setModalVisible(false)} 
        width={600}
      >
        <Form form={form} layout="vertical">
          <Form.Item name="name" label="角色名称" rules={[{ required: true, message: '请输入角色名称' }]}><Input /></Form.Item>
          <Form.Item name="code" label="角色编码" rules={[{ required: true, message: '请输入角色编码' }]}><Input disabled={!!editingId} /></Form.Item>
          <Form.Item name="description" label="描述"><Input.TextArea /></Form.Item>
          <Form.Item name="permissions" label="权限">
            <Checkbox.Group options={permissions} />
          </Form.Item>
        </Form>
      </Modal>
    </Card>
  )
}

export default RoleManagement
