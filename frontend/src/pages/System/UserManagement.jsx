import React, { useState } from 'react'
import { Table, Card, Button, Space, Modal, Form, Input, Select, message } from 'antd'
import { PlusOutlined, EditOutlined, DeleteOutlined } from '@ant-design/icons'

function UserManagement() {
  const [modalVisible, setModalVisible] = useState(false)
  const [form] = Form.useForm()

  const columns = [
    { title: '用户名', dataIndex: 'username', key: 'username' },
    { title: '姓名', dataIndex: 'real_name', key: 'real_name' },
    { title: '角色', dataIndex: 'role', key: 'role' },
    { title: '所属车间', dataIndex: 'workshop', key: 'workshop' },
    { title: '状态', dataIndex: 'status', key: 'status', render: (s) => s ? '启用' : '禁用' },
    { title: '操作', key: 'action', render: () => (
      <Space>
        <Button type="link" icon={<EditOutlined />}>编辑</Button>
        <Button type="link" danger icon={<DeleteOutlined />}>删除</Button>
      </Space>
    )},
  ]

  const handleAdd = () => {
    form.resetFields()
    setModalVisible(true)
  }

  const handleSave = () => {
    form.validateFields().then(values => {
      message.success('保存成功')
      setModalVisible(false)
    })
  }

  return (
    <Card title="用户管理" extra={<Button type="primary" icon={<PlusOutlined />} onClick={handleAdd}>新增用户</Button>}>
      <Table columns={columns} dataSource={[]} rowKey="id" />
      <Modal title="用户信息" open={modalVisible} onOk={handleSave} onCancel={() => setModalVisible(false)}>
        <Form form={form} layout="vertical">
          <Form.Item name="username" label="用户名" rules={[{ required: true }]}><Input /></Form.Item>
          <Form.Item name="password" label="密码" rules={[{ required: true }]}><Input.Password /></Form.Item>
          <Form.Item name="real_name" label="姓名" rules={[{ required: true }]}><Input /></Form.Item>
          <Form.Item name="role_id" label="角色" rules={[{ required: true }]}>
            <Select options={[{ label: '系统管理员', value: 1 }, { label: '生产主管', value: 2 }, { label: '普通用户', value: 3 }]} />
          </Form.Item>
          <Form.Item name="workshop" label="所属车间"><Input /></Form.Item>
        </Form>
      </Modal>
    </Card>
  )
}

export default UserManagement
