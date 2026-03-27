import React, { useState, useEffect } from 'react'
import { Outlet, useNavigate, useLocation } from 'react-router-dom'
import { Layout, Menu, Avatar, Dropdown, Space, Breadcrumb, message } from 'antd'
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
  SyncOutlined,
} from '@ant-design/icons'
import { authApi } from '../../services/api'

const { Header, Sider, Content, Footer } = Layout

// 所有菜单配置
const allMenuItems = [
  {
    key: '/dashboard',
    icon: <DashboardOutlined />,
    label: '生产总览',
    permission: 'dashboard:read',
  },
  {
    key: '/report-work',
    icon: <FileTextOutlined />,
    label: '报工管理',
    permission: 'report_work:read',
    children: [
      {
        key: '/report-work/list',
        label: '报工列表',
        permission: 'report_work:read',
      },
    ],
  },
  {
    key: '/equipment',
    icon: <ToolOutlined />,
    label: '设备管理',
    permission: 'equipment:read',
    children: [
      {
        key: '/equipment/status',
        label: '设备状态',
        permission: 'equipment:read',
      },
    ],
  },
  {
    key: '/inventory',
    icon: <DatabaseOutlined />,
    label: '库存管理',
    permission: 'inventory:read',
    children: [
      {
        key: '/inventory/list',
        label: '库存列表',
        permission: 'inventory:read',
      },
    ],
  },
  {
    key: '/analysis',
    icon: <LineChartOutlined />,
    label: '数据分析',
    permission: 'analysis:read',
    children: [
      {
        key: '/analysis/output',
        label: '产量分析',
        permission: 'analysis:read',
      },
      {
        key: '/analysis/efficiency',
        label: '效率分析',
        permission: 'analysis:read',
      },
      {
        key: '/analysis/exception',
        label: '异常分析',
        permission: 'analysis:read',
      },
      {
        key: '/analysis/compare',
        label: '对比分析',
        permission: 'analysis:read',
      },
      {
        key: '/analysis/report-work',
        label: '报工数据分析',
        permission: 'analysis:read',
      },
    ],
  },
  {
    key: '/export',
    icon: <DownloadOutlined />,
    label: '数据导出',
    permission: 'export',
  },
  {
    key: '/system',
    icon: <SettingOutlined />,
    label: '系统管理',
    permission: 'system:users',
    children: [
      {
        key: '/system/users',
        label: '用户管理',
        permission: 'system:users',
      },
      {
        key: '/system/roles',
        label: '角色管理',
        permission: 'system:users',
      },
      {
        key: '/system/config',
        label: '系统配置',
        permission: 'system:config',
      },
      {
        key: '/system/tasks',
        label: '定时任务',
        permission: 'system:config',
      },
      {
        key: '/system/logs',
        label: '操作日志',
        permission: 'system:users',
      },
      {
        key: '/system/sync',
        icon: <SyncOutlined />,
        label: '数据同步',
        permission: 'system:config',
      },
    ],
  },
]

// 根据权限过滤菜单
function filterMenuByPermissions(menuItems, permissions) {
  // 如果有 all 权限，返回所有菜单
  if (permissions.includes('all')) {
    return menuItems
  }

  return menuItems
    .filter(item => {
      // 检查当前菜单项是否有权限
      if (item.permission && !permissions.includes(item.permission)) {
        return false
      }
      return true
    })
    .map(item => {
      // 如果有子菜单，递归过滤
      if (item.children) {
        const filteredChildren = item.children.filter(child => 
          !child.permission || permissions.includes(child.permission)
        )
        if (filteredChildren.length > 0) {
          return { ...item, children: filteredChildren }
        }
        return null
      }
      return item
    })
    .filter(Boolean)
}

function BasicLayout() {
  const [collapsed, setCollapsed] = useState(false)
  const [userInfo, setUserInfo] = useState(null)
  const [menuItems, setMenuItems] = useState([])
  const navigate = useNavigate()
  const location = useLocation()

  // 获取当前用户信息
  const fetchUserInfo = async () => {
    try {
      const res = await authApi.getUserInfo()
      if (res?.code === 200 && res?.data) {
        setUserInfo(res.data)
        // 根据权限过滤菜单
        const permissions = res.data.permissions || []
        const filteredMenu = filterMenuByPermissions(allMenuItems, permissions)
        setMenuItems(filteredMenu)
      } else {
        // 获取用户信息失败，跳转登录页
        localStorage.removeItem('access_token')
        localStorage.removeItem('refresh_token')
        navigate('/login')
      }
    } catch (error) {
      // 请求失败，跳转登录页
      localStorage.removeItem('access_token')
      localStorage.removeItem('refresh_token')
      navigate('/login')
    }
  }

  useEffect(() => {
    const token = localStorage.getItem('access_token')
    if (!token) {
      navigate('/login')
      return
    }
    fetchUserInfo()
  }, [navigate])

  const handleMenuClick = ({ key }) => {
    navigate(key)
  }

  const handleUserMenuClick = ({ key }) => {
    if (key === 'logout') {
      // 清除 token 并跳转登录页
      localStorage.removeItem('access_token')
      localStorage.removeItem('refresh_token')
      message.success('已退出登录')
      navigate('/login')
    } else if (key === 'profile') {
      message.info('个人信息功能开发中')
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

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Sider
        trigger={null}
        collapsible
        collapsed={collapsed}
        style={{
          overflow: 'auto',
          height: '100vh',
          position: 'fixed',
          left: 0,
          top: 0,
          bottom: 0,
        }}
      >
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
      <Layout style={{ marginLeft: collapsed ? 80 : 200, transition: 'margin-left 0.2s' }}>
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
              <span>{userInfo?.real_name || userInfo?.username || '用户'}</span>
              {userInfo?.role_name && <span style={{ color: '#999' }}>({userInfo.role_name})</span>}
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
