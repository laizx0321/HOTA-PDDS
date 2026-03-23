"""
导出工具
"""

import io
from openpyxl import Workbook
from django.http import HttpResponse


def export_to_excel(data, headers, filename='export.xlsx'):
    """
    导出数据到Excel

    Args:
        data: 数据列表，每个元素是一个字典
        headers: 表头列表，格式为 [('字段名', '显示名'), ...]
        filename: 导出文件名

    Returns:
        HttpResponse对象
    """
    wb = Workbook()
    ws = wb.active
    ws.title = 'Sheet1'

    # 写入表头
    header_names = [h[1] for h in headers]
    ws.append(header_names)

    # 写入数据
    for row_data in data:
        row = [row_data.get(h[0], '') for h in headers]
        ws.append(row)

    # 保存到内存
    output = io.BytesIO()
    wb.save(output)
    output.seek(0)

    # 返回响应
    response = HttpResponse(
        output.getvalue(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename="{filename}"'

    return response


def export_to_pdf(data, headers, filename='export.pdf'):
    """
    导出数据到PDF

    Args:
        data: 数据列表
        headers: 表头列表
        filename: 导出文件名

    Returns:
        HttpResponse对象
    """
    # TODO: 实现PDF导出功能
    pass
