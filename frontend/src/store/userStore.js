import { create } from 'zustand'
import { authApi } from '../services/api'

const useUserStore = create((set) => ({
  // 状态
  userInfo: null,
  token: localStorage.getItem('access_token') || null,
  permissions: [],

  // 登录
  login: async (username, password) => {
    const res = await authApi.login({ username, password })
    localStorage.setItem('access_token', res.access)
    localStorage.setItem('refresh_token', res.refresh)
    set({ token: res.access })
    return res
  },

  // 登出
  logout: async () => {
    try {
      await authApi.logout()
    } catch (e) {
      // 忽略错误
    }
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    set({ userInfo: null, token: null, permissions: [] })
  },

  // 获取用户信息
  fetchUserInfo: async () => {
    const res = await authApi.getUserInfo()
    set({ userInfo: res, permissions: res.permissions || [] })
    return res
  },

  // 检查权限
  hasPermission: (permission) => {
    const { permissions } = useUserStore.getState()
    if (permissions.includes('all')) return true
    return permissions.includes(permission)
  },
}))

export default useUserStore
