import React, { useState, useEffect } from 'react'
import { Table, Card, Button, Space, Modal, Form, Input, Select, message, Popconfirm, Tag } from 'antd'
import { PlusOutlined, EditOutlined, DeleteOutlined, KeyOutlined } from '@ant-design/icons'
import { systemApi } from '../../services/api'

function UserManagement() {
  const [loading, setLoading] = useState(false)
  const [data, setData] = useState([])
  const [roles, setRoles] = useState([])
  const [modalVisible, setModalVisible] = useState(false)
  const [passwordModalVisible, setPasswordModalVisible] = useState(false)
  const [editingId, setEditingId] = useState(null)
  const [form] = Form.useForm()
  const [passwordForm] = Form.useForm()

  const columns = [
    { title: '用户名', dataIndex: 'username', key: 'username' },
    { title: '姓名', dataIndex: 'real_name', key: 'real_name' },
    { title: '角色', dataIndex: 'role_name', key: 'role_name' },
    { title: '所属车间', dataIndex: 'workshop', key: 'workshop', render: (v) => v || '-' },
    { title: '状态', dataIndex: 'status', key: 'status', render: (s) => s ? <Tag color="green">启用</Tag> : <Tag color="red">禁用</Tag> },
    { title: '操作', key: 'action', render: (_, record) => (
      <Space>
        <Button type="link" icon={<EditOutlined />} onClick={() => handleEdit(record)}>编辑</Button>
        <Button type="link" icon={<KeyOutlined />} onClick={() => handleResetPassword(record)}>重置密码</Button>
        <Popconfirm title="确定删除该用户？" onConfirm={() => handleDelete(record.id)}>
          <Button type="link" danger icon={<DeleteOutlined />}>删除</Button>
        </Popconfirm>
      </Space>
    )},
  ]

  const fetchData = async () => {
    setLoading(true)
    try {
      const res = await systemApi.getUsers()
      if (res?.code === 200) {
        setData(res.data?.results || [])
      }
    } catch (error) {
      message.error('获取用户列表失败')
    } finally {
      setLoading(false)
    }
  }

  const fetchRoles = async () => {
    try {
      const res = await systemApi.getRoles()
      if (res?.code === 200) {
        setRoles((res.data || []).map(r => ({ label: r.name, value: r.id })))
      }
    } catch (error) {
      console.error('获取角色列表失败')
    }
  }

  useEffect(() => {
    fetchData()
    fetchRoles()
  }, [])

  const handleAdd = () => {
    setEditingId(null)
    form.resetFields()
    setModalVisible(true)
  }

  const handleEdit = async (record) => {
    setEditingId(record.id)
    try {
      const res = await systemApi.getUserDetail(record.id)
      if (res?.code === 200) {
        form.setFieldsValue({
          username: res.data.username,
          real_name: res.data.real_name,
          email: res.data.email,
          phone: res.data.phone,
          role: res.data.role,
          workshop: res.data.workshop,
          status: res.data.status,
        })
        setModalVisible(true)
      }
    } catch (error) {
      message.error('获取用户详情失败')
    }
  }

  const handleSave = async () => {
    try {
      const values = await form.validateFields()
      let res
      if (editingId) {
        res = await systemApi.updateUser(editingId, values)
      } else {
        res = await systemApi.createUser(values)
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
      const res = await systemApi.deleteUser(id)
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

  const handleResetPassword = (record) => {
    setEditingId(record.id)
    passwordForm.resetFields()
    setPasswordModalVisible(true)
  }

  const handleResetPasswordSubmit = async () => {
    try {
      const values = await passwordForm.validateFields()
      const res = await systemApi.resetPassword(editingId, values)
      if (res?.code === 200) {
        message.success('密码重置成功')
        setPasswordModalVisible(false)
      } else {
        message.error(res?.message || '密码重置失败')
      }
    } catch (error) {
      message.error('密码重置失败')
    }
  }

  return (
    <Card title="用户管理" extra={<Button type="primary" icon={<PlusOutlined />} onClick={handleAdd}>新增用户</Button>}>
      <Table columns={columns} dataSource={data} rowKey="id" loading={loading} />
      
      <Modal 
        title={editingId ? '编辑用户' : '新增用户'} 
        open={modalVisible} 
        onOk={handleSave} 
        onCancel={() => setModalVisible(false)}
      >
        <Form form={form} layout="vertical">
          <Form.Item name="username" label="用户名" rules={[{ required: true, message: '请输入用户名' }]}>
            <Input disabled={!!editingId} />
          </Form.Item>
          {!editingId && (
            <Form.Item name="password" label="密码" rules={[{ required: true, message: '请输入密码' }]}>
              <Input.Password />
            </Form.Item>
          )}
          <Form.Item name="real_name" label="姓名" rules={[{ required: true, message: '请输入姓名' }]}>
            <Input />
          </Form.Item>
          <Form.Item name="role" label="角色" rules={[{ required: true, message: '请选择角色' }]}>
            <Select options={roles} />
          </Form.Item>
          <Form.Item name="workshop" label="所属车间">
            <Input />
          </Form.Item>
          <Form.Item name="email" label="邮箱">
            <Input />
          </Form.Item>
          <Form.Item name="phone" label="手机号">
            <Input />
          </Form.Item>
        </Form>
      </Modal>

      <Modal 
        title="重置密码" 
        open={passwordModalVisible} 
        onOk={handleResetPasswordSubmit} 
        onCancel={() => setPasswordModalVisible(false)}
      >
        <Form form={passwordForm} layout="vertical">
          <Form.Item name="password" label="新密码" rules={[{ required: true, message: '请输入新密码' }]}>
            <Input.Password />
          </Form.Item>
        </Form>
      </Modal>
    </Card>
  )
}

export default UserManagement
