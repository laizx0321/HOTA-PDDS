import React from 'react'
import { Card, Form, Input, Button, Switch, InputNumber, message } from 'antd'

function SystemConfig() {
  const [form] = Form.useForm()

  const initialValues = {
    sync_interval: 60,
    data_retention_days: 365,
    alert_enabled: true,
    export_max_rows: 10000,
  }

  const handleSave = () => {
    form.validateFields().then(values => {
      message.success('配置保存成功')
    })
  }

  return (
    <Card title="系统配置" extra={<Button type="primary" onClick={handleSave}>保存配置</Button>}>
      <Form form={form} layout="vertical" initialValues={initialValues} style={{ maxWidth: 600 }}>
        <Form.Item name="sync_interval" label="数据同步间隔（秒）" rules={[{ required: true }]}>
          <InputNumber min={10} max={3600} style={{ width: '100%' }} />
        </Form.Item>
        <Form.Item name="data_retention_days" label="数据保留天数" rules={[{ required: true }]}>
          <InputNumber min={30} max={3650} style={{ width: '100%' }} />
        </Form.Item>
        <Form.Item name="alert_enabled" label="告警开关" valuePropName="checked">
          <Switch />
        </Form.Item>
        <Form.Item name="export_max_rows" label="导出最大行数" rules={[{ required: true }]}>
          <InputNumber min={1000} max={100000} style={{ width: '100%' }} />
        </Form.Item>
      </Form>
    </Card>
  )
}

export default SystemConfig
