import React from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import BasicLayout from './components/Layout/BasicLayout'
import Login from './pages/Login'
import Dashboard from './pages/Dashboard'
import ReportWorkList from './pages/ReportWork/ReportWorkList'
import EquipmentStatus from './pages/Equipment/EquipmentStatus'
import InventoryList from './pages/Inventory/InventoryList'
import OutputAnalysis from './pages/Analysis/OutputAnalysis'
import EfficiencyAnalysis from './pages/Analysis/EfficiencyAnalysis'
import ExceptionAnalysis from './pages/Analysis/ExceptionAnalysis'
import CompareAnalysis from './pages/Analysis/CompareAnalysis'
import ReportWorkAnalysis from './pages/Analysis/ReportWorkAnalysis'
import ExportPage from './pages/Export'
import UserManagement from './pages/System/UserManagement'
import RoleManagement from './pages/System/RoleManagement'
import SystemConfig from './pages/System/SystemConfig'
import TaskManagement from './pages/System/TaskManagement'
import OperationLogs from './pages/System/OperationLogs'
import SyncManager from './pages/System/SyncManager'

function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/" element={<BasicLayout />}>
        <Route index element={<Navigate to="/dashboard" replace />} />
        <Route path="dashboard" element={<Dashboard />} />
        
        {/* 报工管理 */}
        <Route path="report-work">
          <Route index element={<Navigate to="list" replace />} />
          <Route path="list" element={<ReportWorkList />} />
        </Route>
        
        {/* 设备管理 */}
        <Route path="equipment">
          <Route index element={<Navigate to="status" replace />} />
          <Route path="status" element={<EquipmentStatus />} />
        </Route>
        
        {/* 库存管理 */}
        <Route path="inventory">
          <Route index element={<Navigate to="list" replace />} />
          <Route path="list" element={<InventoryList />} />
        </Route>
        
        {/* 数据分析 */}
        <Route path="analysis">
          <Route index element={<Navigate to="output" replace />} />
          <Route path="output" element={<OutputAnalysis />} />
          <Route path="efficiency" element={<EfficiencyAnalysis />} />
          <Route path="exception" element={<ExceptionAnalysis />} />
          <Route path="compare" element={<CompareAnalysis />} />
          <Route path="report-work" element={<ReportWorkAnalysis />} />
        </Route>
        
        {/* 数据导出 */}
        <Route path="export" element={<ExportPage />} />
        
        {/* 系统管理 */}
        <Route path="system">
          <Route index element={<Navigate to="users" replace />} />
          <Route path="users" element={<UserManagement />} />
          <Route path="roles" element={<RoleManagement />} />
          <Route path="config" element={<SystemConfig />} />
          <Route path="tasks" element={<TaskManagement />} />
          <Route path="logs" element={<OperationLogs />} />
          <Route path="sync" element={<SyncManager />} />
        </Route>
      </Route>
    </Routes>
  )
}

export default App
