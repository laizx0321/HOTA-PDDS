import React, { useState } from 'react'
import { Outlet, useNavigate, useLocation } from 'react-router-dom'
import { Layout, Menu, Avatar, Dropdown, Space, Breadcrumb } from 'antd'
import {
  DashboardOutlined,
  FileTextOutlined,
  ToolOutlined,
  DatabaseOutlined,
  LineChartOutlined,
  DownloadOutlined,
  SettingOutlined,
  UserOutlined,
  LogoutOutlined,
  MenuFoldOutlined,
  MenuUnfoldOutlined,
} from '@ant-design/icons'

const { Header, Sider, Content, Footer } = Layout

const menuItems = [
  {
    key: '/dashboard',
    icon: <DashboardOutlined />,
    label: '生产总览',
  },
  {
    key: '/report-work',
    icon: <FileTextOutlined />,
    label: '报工管理',
    children: [
      {
        key: '/report-work/list',
        label: '报工列表',
      },
    ],
  },
  {
    key: '/equipment',
    icon: <ToolOutlined />,
    label: '设备管理',
    children: [
      {
        key: '/equipment/status',
        label: '设备状态',
      },
    ],
  },
  {
    key: '/inventory',
    icon: <DatabaseOutlined />,
    label: '库存管理',
    children: [
      {
        key: '/inventory/list',
        label: '库存列表',
      },
    ],
  },
  {
    key: '/analysis',
    icon: <LineChartOutlined />,
    label: '数据分析',
    children: [
      {
        key: '/analysis/output',
        label: '产量分析',
      },
      {
        key: '/analysis/efficiency',
        label: '效率分析',
      },
      {
        key: '/analysis/exception',
        label: '异常分析',
      },
      {
        key: '/analysis/compare',
        label: '对比分析',
      },
    ],
  },
  {
    key: '/export',
    icon: <DownloadOutlined />,
    label: '数据导出',
  },
  {
    key: '/system',
    icon: <SettingOutlined />,
    label: '系统管理',
    children: [
      {
        key: '/system/users',
        label: '用户管理',
      },
      {
        key: '/system/roles',
        label: '角色管理',
      },
      {
        key: '/system/config',
        label: '系统配置',
      },
      {
        key: '/system/tasks',
        label: '定时任务',
      },
      {
        key: '/system/logs',
        label: '操作日志',
      },
    ],
  },
]

const userMenuItems = [
  {
    key: 'profile',
    icon: <UserOutlined />,
    label: '个人信息',
  },
  {
    key: 'logout',
    icon: <LogoutOutlined />,
    label: '退出登录',
  },
]

function BasicLayout() {
  const [collapsed, setCollapsed] = useState(false)
  const navigate = useNavigate()
  const location = useLocation()

  const handleMenuClick = ({ key }) => {
    navigate(key)
  }

  const handleUserMenuClick = ({ key }) => {
    if (key === 'logout') {
      // TODO: 处理退出登录
      navigate('/login')
    }
  }

  // 生成面包屑
  const getBreadcrumbItems = () => {
    const pathSnippets = location.pathname.split('/').filter((i) => i)
    const breadcrumbItems = [
      {
        title: '首页',
      },
    ]

    let currentPath = ''
    pathSnippets.forEach((snippet, index) => {
      currentPath += `/${snippet}`
      const menuItem = menuItems.find((item) => item.key === currentPath) ||
        menuItems.flatMap((item) => item.children || []).find((item) => item.key === currentPath)

      if (menuItem) {
        breadcrumbItems.push({
          title: menuItem.label,
        })
      }
    })

    return breadcrumbItems
  }

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Sider trigger={null} collapsible collapsed={collapsed}>
        <div style={{ height: 32, margin: 16, background: 'rgba(255, 255, 255, 0.2)', borderRadius: 4, display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#fff', fontWeight: 'bold' }}>
          {collapsed ? 'H' : '和泰生产系统'}
        </div>
        <Menu
          theme="dark"
          mode="inline"
          selectedKeys={[location.pathname]}
          items={menuItems}
          onClick={handleMenuClick}
        />
      </Sider>
      <Layout>
        <Header style={{ padding: '0 16px', background: '#fff', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <Space>
            {React.createElement(collapsed ? MenuUnfoldOutlined : MenuFoldOutlined, {
              className: 'trigger',
              onClick: () => setCollapsed(!collapsed),
              style: { fontSize: 18, cursor: 'pointer' },
            })}
            <Breadcrumb items={getBreadcrumbItems()} />
          </Space>
          <Dropdown menu={{ items: userMenuItems, onClick: handleUserMenuClick }}>
            <Space style={{ cursor: 'pointer' }}>
              <Avatar icon={<UserOutlined />} />
              <span>管理员</span>
            </Space>
          </Dropdown>
        </Header>
        <Content style={{ margin: '16px', padding: 24, background: '#fff', minHeight: 280 }}>
          <Outlet />
        </Content>
        <Footer style={{ textAlign: 'center' }}>
          和泰生产数据显示系统 ©2024 Created by Hetai Team
        </Footer>
      </Layout>
    </Layout>
  )
}

export default BasicLayout
