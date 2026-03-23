import React, { useState } from 'react'
import { Table, Card, Button, Space, Modal, Form, Input, Checkbox, message } from 'antd'
import { PlusOutlined, EditOutlined, DeleteOutlined } from '@ant-design/icons'

function RoleManagement() {
  const [modalVisible, setModalVisible] = useState(false)
  const [form] = Form.useForm()

  const columns = [
    { title: '角色名称', dataIndex: 'name', key: 'name' },
    { title: '角色编码', dataIndex: 'code', key: 'code' },
    { title: '描述', dataIndex: 'description', key: 'description' },
    { title: '操作', key: 'action', render: () => (
      <Space>
        <Button type="link" icon={<EditOutlined />}>编辑</Button>
        <Button type="link" danger icon={<DeleteOutlined />}>删除</Button>
      </Space>
    )},
  ]

  const permissions = [
    { label: '查看报工数据', value: 'report_work:read' },
    { label: '导出报工数据', value: 'report_work:export' },
    { label: '查看设备数据', value: 'equipment:read' },
    { label: '查看库存数据', value: 'inventory:read' },
    { label: '查看分析数据', value: 'analysis:read' },
    { label: '用户管理', value: 'system:users' },
    { label: '系统配置', value: 'system:config' },
  ]

  return (
    <Card title="角色管理" extra={<Button type="primary" icon={<PlusOutlined />} onClick={() => { form.resetFields(); setModalVisible(true) }}>新增角色</Button>}>
      <Table columns={columns} dataSource={[]} rowKey="id" />
      <Modal title="角色信息" open={modalVisible} onOk={() => { message.success('保存成功'); setModalVisible(false) }} onCancel={() => setModalVisible(false)} width={600}>
        <Form form={form} layout="vertical">
          <Form.Item name="name" label="角色名称" rules={[{ required: true }]}><Input /></Form.Item>
          <Form.Item name="code" label="角色编码" rules={[{ required: true }]}><Input /></Form.Item>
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
