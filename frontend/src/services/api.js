import request from './request'

// 认证接口
export const authApi = {
  login: (data) => request.post('/auth/login/', data),
  logout: () => request.post('/auth/logout/'),
  refresh: (data) => request.post('/auth/refresh/', data),
  getUserInfo: () => request.get('/auth/userinfo/'),
  changePassword: (data) => request.post('/auth/password/', data),
}

// 基础数据接口
export const basicsApi = {
  getWorkshops: () => request.get('/basics/workshops/'),
  getLines: (params) => request.get('/basics/lines/', { params }),
  getTeams: (params) => request.get('/basics/teams/', { params }),
  getDevices: (params) => request.get('/basics/devices/', { params }),
  getMaterials: (params) => request.get('/basics/materials/', { params }),
  getWarehouses: () => request.get('/basics/warehouses/'),
}

// 报工接口
export const reportWorkApi = {
  getList: (params) => request.get('/report-work/', { params }),
  getDetail: (id) => request.get(`/report-work/${id}/`),
  getStatistics: (params) => request.get('/report-work/statistics/', { params }),
  getStatisticsByLine: (params) => request.get('/report-work/statistics/by-line/', { params }),
  getStatisticsByProduct: (params) => request.get('/report-work/statistics/by-product/', { params }),
  getAnalysis: (params) => request.get('/report-work/analysis/', { params }),
  export: (params) => request.get('/report-work/export/', { params, responseType: 'blob' }),
}

// 数据同步接口
export const syncApi = {
  syncReportWork: (params) => request.post('/sync/report-work/', params),
  syncEquipment: (params) => request.post('/sync/equipment/', params),
  syncInventory: () => request.post('/sync/inventory/'),
  getStatus: (params) => request.get('/sync/status/', { params }),
  getLogs: (params) => request.get('/sync/logs/', { params }),
  getConfig: () => request.get('/sync/config/'),
  updateConfig: (data) => request.put('/sync/config/', data),
}

// 设备接口
export const equipmentApi = {
  getList: (params) => request.get('/equipment/', { params }),
  getDetail: (id) => request.get(`/equipment/${id}/`),
  getStatusSummary: (params) => request.get('/equipment/status-summary/', { params }),
  getTimeline: (id, params) => request.get(`/equipment/${id}/timeline/`, { params }),
  getOEE: (id, params) => request.get(`/equipment/${id}/oee/`, { params }),
  getStatistics: (params) => request.get('/equipment/statistics/', { params }),
}

// 库存接口
export const inventoryApi = {
  getList: (params) => request.get('/inventory/', { params }),
  getDetail: (id) => request.get(`/inventory/${id}/`),
  getAlert: (params) => request.get('/inventory/alert/', { params }),
  getStatistics: (params) => request.get('/inventory/statistics/', { params }),
  export: (params) => request.get('/inventory/export/', { params, responseType: 'blob' }),
}

// 分析接口
export const analysisApi = {
  getOutput: (params) => request.get('/analysis/output/', { params }),
  getEfficiency: (params) => request.get('/analysis/efficiency/', { params }),
  getException: (params) => request.get('/analysis/exception/', { params }),
  getCompare: (params) => request.get('/analysis/compare/', { params }),
  getDashboard: () => request.get('/analysis/dashboard/'),
}

// 系统管理接口
export const systemApi = {
  // 用户管理
  getUsers: (params) => request.get('/system/users/', { params }),
  createUser: (data) => request.post('/system/users/create/', data),
  getUserDetail: (id) => request.get(`/system/users/${id}/`),
  updateUser: (id, data) => request.post(`/system/users/${id}/update/`, data),
  deleteUser: (id) => request.post(`/system/users/${id}/delete/`),
  resetPassword: (id, data) => request.post(`/system/users/${id}/reset-password/`, data),

  // 角色管理
  getRoles: () => request.get('/system/roles/'),
  createRole: (data) => request.post('/system/roles/create/', data),
  getRoleDetail: (id) => request.get(`/system/roles/${id}/`),
  updateRole: (id, data) => request.post(`/system/roles/${id}/update/`, data),
  deleteRole: (id) => request.post(`/system/roles/${id}/delete/`),

  // 系统配置
  getConfig: () => request.get('/system/config/'),
  updateConfig: (data) => request.post('/system/config/update/', data),

  // 定时任务
  getTasks: () => request.get('/system/tasks/'),
  getTaskDetail: (id) => request.get(`/system/tasks/${id}/`),
  toggleTask: (id, data) => request.post(`/system/tasks/${id}/toggle/`, data),
  runTask: (id) => request.post(`/system/tasks/${id}/run/`),
  getTaskLogs: (id, params) => request.get(`/system/tasks/${id}/logs/`, { params }),

  // 操作日志
  getLogs: (params) => request.get('/system/logs/', { params }),
}
