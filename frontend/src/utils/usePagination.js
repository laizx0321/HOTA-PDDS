import { useState, useCallback } from 'react'

/**
 * 通用分页 Hook
 * 
 * @param {Object} options - 配置选项
 * @param {number} options.defaultPageSize - 默认每页条数
 * @param {number} options.defaultCurrent - 默认当前页
 * @returns {Object} 分页状态和方法
 * 
 * @example
 * const { pagination, handleTableChange, resetPagination } = usePagination({ defaultPageSize: 20 })
 * 
 * // 在 Table 中使用
 * <Table
 *   pagination={{
 *     current: pagination.current,
 *     pageSize: pagination.pageSize,
 *     total: pagination.total,
 *     showSizeChanger: true,
 *     showTotal: (total) => `共 ${total} 条`,
 *   }}
 *   onChange={handleTableChange}
 * />
 * 
 * // 更新分页数据（在 fetch 成功后调用）
 * updatePagination({ current: res.data.current_page, total: res.data.count })
 */
export function usePagination(options = {}) {
  const { defaultPageSize = 20, defaultCurrent = 1 } = options

  const [pagination, setPagination] = useState({
    current: defaultCurrent,
    pageSize: defaultPageSize,
    total: 0,
  })

  // 处理表格分页变化（页码切换、每页条数切换）
  const handleTableChange = useCallback((pag) => {
    setPagination((prev) => ({
      ...prev,
      current: pag.current,
      pageSize: pag.pageSize,
    }))
    // 返回新的分页参数，供调用者使用
    return { page: pag.current, page_size: pag.pageSize }
  }, [])

  // 更新分页数据（通常在 fetch 成功后调用）
  const updatePagination = useCallback(({ current, total, pageSize }) => {
    setPagination((prev) => ({
      ...prev,
      ...(current !== undefined && { current }),
      ...(total !== undefined && { total }),
      ...(pageSize !== undefined && { pageSize }),
    }))
  }, [])

  // 重置分页到第一页
  const resetPagination = useCallback(() => {
    setPagination((prev) => ({
      ...prev,
      current: defaultCurrent,
    }))
    return { page: defaultCurrent, page_size: pagination.pageSize }
  }, [defaultCurrent, pagination.pageSize])

  // 获取当前分页参数
  const getPaginationParams = useCallback(() => {
    return { page: pagination.current, page_size: pagination.pageSize }
  }, [pagination])

  return {
    pagination,
    handleTableChange,
    updatePagination,
    resetPagination,
    getPaginationParams,
  }
}

export default usePagination
