"""
SAP客户端抽象层

提供统一接口，支持 Mock 和 RFC 两种实现。
通过 settings.SAP_CLIENT_TYPE 切换：'mock' | 'rfc'
"""

import random
import logging
from abc import ABC, abstractmethod
from datetime import datetime, timedelta

from django.conf import settings

logger = logging.getLogger(__name__)


class SAPClientInterface(ABC):
    """SAP客户端抽象接口"""

    @abstractmethod
    def connect(self) -> bool:
        """建立连接"""

    @abstractmethod
    def disconnect(self) -> None:
        """断开连接"""

    @abstractmethod
    def test_connection(self) -> dict:
        """测试连接，返回状态信息"""

    @abstractmethod
    def fetch_report_work(self, date_from: str = None, date_to: str = None) -> list:
        """
        获取报工数据

        Args:
            date_from: 起始日期 YYYY-MM-DD
            date_to: 结束日期 YYYY-MM-DD

        Returns:
            报工数据列表，每条记录为字典
        """

    @abstractmethod
    def fetch_equipment(self, date_from: str = None, date_to: str = None) -> list:
        """
        获取设备数据

        Args:
            date_from: 起始日期 YYYY-MM-DD
            date_to: 结束日期 YYYY-MM-DD

        Returns:
            设备数据列表
        """

    @abstractmethod
    def fetch_inventory(self) -> list:
        """
        获取库存数据

        Returns:
            库存数据列表
        """


class SAPMockClient(SAPClientInterface):
    """
    Mock客户端 - 开发阶段使用

    返回结构与真实RFC接口一致的模拟数据，
    确保后续切换到RFC客户端时业务代码无需修改。
    """

    # 预置数据
    WORKSHOPS = ['车间A', '车间B', '车间C']
    LINES = {'车间A': ['A01', 'A02', 'A03'], '车间B': ['B01', 'B02'], '车间C': ['C01']}
    PRODUCTS = [
        {'code': 'P001', 'name': '产品A'},
        {'code': 'P002', 'name': '产品B'},
        {'code': 'P003', 'name': '产品C'},
    ]
    PROCESSES = [
        {'code': 'OP10', 'name': '工序1-粗加工'},
        {'code': 'OP20', 'name': '工序2-精加工'},
        {'code': 'OP30', 'name': '工序3-组装'},
        {'code': 'OP40', 'name': '工序4-检验'},
    ]
    OPERATORS = [
        {'id': 'OP001', 'name': '张三'},
        {'id': 'OP002', 'name': '李四'},
        {'id': 'OP003', 'name': '王五'},
    ]
    DEVICES = [
        {'code': 'DEV001', 'name': '注塑机01', 'type': '注塑机'},
        {'code': 'DEV002', 'name': '注塑机02', 'type': '注塑机'},
        {'code': 'DEV003', 'name': '冲压机01', 'type': '冲压机'},
        {'code': 'DEV004', 'name': '冲压机02', 'type': '冲压机'},
        {'code': 'DEV005', 'name': '装配线01', 'type': '装配线'},
    ]
    MATERIALS = [
        {'code': 'M001', 'name': '原料A', 'type': '原材料', 'unit': 'kg'},
        {'code': 'M002', 'name': '原料B', 'type': '原材料', 'unit': 'kg'},
        {'code': 'M003', 'name': '半成品C', 'type': '半成品', 'unit': '件'},
        {'code': 'M004', 'name': '成品D', 'type': '成品', 'unit': '件'},
    ]
    WAREHOUSES = ['原料仓', '半成品仓', '成品仓']
    STATUSES = ['running', 'idle', 'fault', 'maintain']
    STATUS_WEIGHTS = [0.7, 0.15, 0.05, 0.1]

    def connect(self) -> bool:
        logger.info('[MockSAP] 连接成功（模拟）')
        return True

    def disconnect(self) -> None:
        logger.info('[MockSAP] 连接已断开（模拟）')

    def test_connection(self) -> dict:
        return {
            'status': 'ok',
            'client_type': 'mock',
            'message': 'Mock客户端连接正常',
        }

    def fetch_report_work(self, date_from: str = None, date_to: str = None) -> list:
        """生成模拟报工数据"""
        if date_from is None:
            date_from = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
        if date_to is None:
            date_to = datetime.now().strftime('%Y-%m-%d')

        start = datetime.strptime(date_from, '%Y-%m-%d')
        end = datetime.strptime(date_to, '%Y-%m-%d')

        data = []
        current = start
        while current <= end:
            # 每天每条产线生成1~3条报工
            for workshop, lines in self.LINES.items():
                for line in lines:
                    for _ in range(random.randint(1, 3)):
                        product = random.choice(self.PRODUCTS)
                        process = random.choice(self.PROCESSES)
                        operator = random.choice(self.OPERATORS)
                        plan_qty = random.randint(100, 1000)
                        actual_qty = int(plan_qty * random.uniform(0.85, 1.05))
                        defect_qty = random.randint(0, int(actual_qty * 0.05))

                        date_str = current.strftime('%Y-%m-%d')
                        hour_start = random.randint(8, 16)
                        hour_end = hour_start + random.randint(2, 6)

                        data.append({
                            'AUFNR': f'WO{current.strftime("%Y%m%d")}{random.randint(1000, 9999)}',
                            'MATNR': product['code'],
                            'MAKTX': product['name'],
                            'VORNR': process['code'],
                            'LTXA1': process['name'],
                            'WERKS': workshop,
                            'ARBPL': '',
                            'GAMNG': plan_qty,
                            'LMNGA': actual_qty,
                            'XMNGA': defect_qty,
                            'PERNR': operator['id'],
                            'SNAME': operator['name'],
                            'BUDAT': date_str,
                            'ERZET': f'{hour_start:02d}0000',
                            'START_TIME': f"{date_str} {hour_start:02d}:00:00",
                            'MEINS': 'PC',
                        })
            current += timedelta(days=1)

        logger.info(f'[MockSAP] 生成报工数据 {len(data)} 条 ({date_from} ~ {date_to})')
        return data

    def fetch_equipment(self, date_from: str = None, date_to: str = None) -> list:
        """生成模拟设备数据"""
        if date_from is None:
            date_from = datetime.now().strftime('%Y-%m-%d')
        if date_to is None:
            date_to = datetime.now().strftime('%Y-%m-%d')

        start = datetime.strptime(date_from, '%Y-%m-%d')
        end = datetime.strptime(date_to, '%Y-%m-%d')

        data = []
        current = start
        while current <= end:
            for device in self.DEVICES:
                status = random.choices(self.STATUSES, weights=self.STATUS_WEIGHTS, k=1)[0]
                run_dur = random.randint(300, 720) if status == 'running' else 0
                idle_dur = random.randint(60, 300) if status == 'idle' else 0
                fault_dur = random.randint(30, 120) if status == 'fault' else 0

                data.append({
                    'EQUNR': device['code'],
                    'EQKTX': device['name'],
                    'EQART': device['type'],
                    'WERKS': random.choice(self.WORKSHOPS),
                    'ARBPL': None,
                    'STATUS': status,
                    'RUN_DURATION': run_dur,
                    'IDLE_DURATION': idle_dur,
                    'FAULT_DURATION': fault_dur,
                    'OEE': round(random.uniform(0.6, 0.95) * 100, 2) if status == 'running' else 0,
                    'BUDAT': current.strftime('%Y-%m-%d'),
                })
            current += timedelta(days=1)

        logger.info(f'[MockSAP] 生成设备数据 {len(data)} 条 ({date_from} ~ {date_to})')
        return data

    def fetch_inventory(self) -> list:
        """生成模拟库存数据"""
        data = []
        for material in self.MATERIALS:
            for warehouse in self.WAREHOUSES:
                qty = round(random.uniform(100, 10000), 2)
                min_stock = round(random.uniform(200, 500), 2)
                max_stock = round(random.uniform(5000, 10000), 2)

                if qty < min_stock:
                    alert = 'low'
                elif qty > max_stock:
                    alert = 'high'
                else:
                    alert = 'normal'

                data.append({
                    'MATNR': material['code'],
                    'MAKTX': material['name'],
                    'MTART': material['type'],
                    'LGORT': warehouse,
                    'LGPLA': f'{warehouse}-{random.choice(["A", "B", "C"])}{random.randint(1, 20):02d}',
                    'MENGE': qty,
                    'MEINS': material['unit'],
                    'MIN_STOCK': min_stock,
                    'MAX_STOCK': max_stock,
                    'ALERT_STATUS': alert,
                    'BUDAT': datetime.now().strftime('%Y-%m-%d'),
                })

        logger.info(f'[MockSAP] 生成库存数据 {len(data)} 条')
        return data


class SAPRFCClient(SAPClientInterface):
    """
    PyRFC客户端 - 生产环境使用

    通过 RFC_READ_TABLE 读取 SAP 标准业务表。
    文档参考：D:\\111\\sap接口文档.md
    """

    # SAP 工厂代码
    FACTORIES = ['1100', '2100', '2200']

    # 单次最大返回行数
    MAX_ROWS = 5000

    def __init__(self):
        self._connection = None

    # ------------------------------------------------------------------ 连接
    def connect(self) -> bool:
        try:
            import pyrfc
            self._connection = pyrfc.Connection(
                ashost=settings.SAP_HOST,
                client=settings.SAP_CLIENT,
                user=settings.SAP_USER,
                passwd=settings.SAP_PASSWORD,
            )
            logger.info('[RFC] SAP连接成功')
            return True
        except ImportError:
            logger.error('[RFC] pyrfc 库未安装，请先安装 SAP NW RFC SDK')
            raise
        except Exception as e:
            logger.error(f'[RFC] SAP连接失败: {e}')
            raise

    def disconnect(self) -> None:
        if self._connection:
            self._connection.close()
            self._connection = None
            logger.info('[RFC] SAP连接已断开')

    def test_connection(self) -> dict:
        if not self._connection:
            self.connect()
        try:
            self._connection.call('RFC_PING')
            return {'status': 'ok', 'client_type': 'rfc', 'message': 'RFC连接正常'}
        except Exception as e:
            return {'status': 'error', 'client_type': 'rfc', 'message': str(e)}

    # --------------------------------------------------------- RFC_READ_TABLE 封装
    def _rfc_read_table(self, table: str, fields: list, options: list = None,
                        row_count: int = MAX_ROWS) -> list:
        """
        调用 RFC_READ_TABLE 读取 SAP 表数据

        Args:
            table: SAP 表名 (如 'AFRU')
            fields: 需要获取的字段列表 (如 ['AUFNR', 'BUDAT'])
            options: 筛选条件列表 (如 ["BUDAT = '20260324'", "WERKS = '1100'"])
            row_count: 最大返回行数

        Returns:
            列表，每条记录为 dict {字段名: 值}
        """
        if not self._connection:
            self.connect()

        # 构建 FIELDS 参数 (pyrfc 需要 list of dict)
        fields_param = [{'FIELDNAME': f} for f in fields]

        # 构建 OPTIONS 参数
        options_param = []
        if options:
            options_param = [{'TEXT': opt} for opt in options]

        result = self._connection.call('RFC_READ_TABLE', **{
            'QUERY_TABLE': table,
            'DELIMITER': '|',
            'FIELDS': fields_param,
            'OPTIONS': options_param,
            'ROWSKIPS': 0,
            'ROWCOUNT': row_count,
        })

        # 解析返回数据（使用FIELDS元数据中的OFFSET和LENGTH）
        returned_fields = result.get('FIELDS', [])
        rows = []
        for item in result.get('DATA', []):
            wa = item['WA']
            row = {}
            # 使用返回的FIELDS元数据解析WA字符串
            for field_meta in returned_fields:
                field_name = field_meta['FIELDNAME']
                offset = int(field_meta['OFFSET'])
                length = int(field_meta['LENGTH'])
                row[field_name] = wa[offset:offset+length].strip()
            # 确保所有请求的字段都存在
            for field in fields:
                if field not in row:
                    row[field] = ''
            rows.append(row)

        logger.info(f'[RFC] {table}: 查询到 {len(rows)} 条数据')
        return rows

    def _rfc_read_table_paged(self, table: str, fields: list, options: list = None) -> list:
        """
        分页读取（超过 MAX_ROWS 时自动分页）
        """
        all_rows = []
        skip = 0

        while True:
            if not self._connection:
                self.connect()

            fields_param = [{'FIELDNAME': f} for f in fields]
            options_param = [{'TEXT': opt} for opt in (options or [])]

            result = self._connection.call('RFC_READ_TABLE', **{
                'QUERY_TABLE': table,
                'DELIMITER': '|',
                'FIELDS': fields_param,
                'OPTIONS': options_param,
                'ROWSKIPS': skip,
                'ROWCOUNT': self.MAX_ROWS,
            })

            data = result.get('DATA', [])
            if not data:
                break

            # 获取SAP返回的字段元数据
            returned_fields_meta = result.get('FIELDS', [])

            for item in data:
                wa = item['WA']
                row = {}
                # 使用返回的FIELDS元数据中的OFFSET和LENGTH解析WA字符串
                for field_meta in returned_fields_meta:
                    field_name = field_meta['FIELDNAME']
                    offset = int(field_meta['OFFSET'])
                    length = int(field_meta['LENGTH'])
                    row[field_name] = wa[offset:offset+length].strip()
                # 确保所有请求的字段都存在（缺失的设为空字符串）
                for field in fields:
                    if field not in row:
                        row[field] = ''
                all_rows.append(row)

            if len(data) < self.MAX_ROWS:
                break

            skip += self.MAX_ROWS
            logger.info(f'[RFC] {table}: 已读取 {len(all_rows)} 条，继续分页...')

        logger.info(f'[RFC] {table}: 共 {len(all_rows)} 条数据')
        return all_rows

    # --------------------------------------------------------- fetch_report_work
    def fetch_report_work(self, date_from: str = None, date_to: str = None, latest_erzet: str = None) -> list:
        """
        获取报工数据：AFRU → AFKO → AFVC → MAKT 四表关联

        Args:
            date_from: 起始日期 YYYY-MM-DD
            date_to: 结束日期 YYYY-MM-DD
            latest_erzet: 最新报工时间 HHMMSS，用于过滤已同步数据

        Returns:
            本地字段结构的报工数据列表
        """
        # 1. 构建日期筛选条件
        if date_from is None:
            date_from = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
        if date_to is None:
            date_to = datetime.now().strftime('%Y-%m-%d')

        sap_date_from = date_from.replace('-', '')
        sap_date_to = date_to.replace('-', '')

        # 2. 查询 AFRU（报工确认表）- 逐个工厂查询后合并
        # SAP端日期过滤：使用AND写法（RFC_READ_TABLE对AFRU表不支持多行日期条件）
        afru_fields = ['AUFNR', 'BUDAT', 'WERKS', 'LMNGA', 'VORNR', 'ERZET', 'XMNGA', 'AUFPL']
        afru_rows = []
        
        for werks in self.FACTORIES:
            # 注意：AFRU表的日期条件必须用AND写法，不能分开写
            afru_options = [f"WERKS = '{werks}' AND BUDAT >= '{sap_date_from}' AND BUDAT <= '{sap_date_to}'"]
            rows = self._rfc_read_table_paged('AFRU', afru_fields, afru_options)
            afru_rows.extend(rows)
            logger.info(f'[RFC] AFRU 工厂 {werks}: 获取 {len(rows)} 条')

        if not afru_rows:
            logger.info('[RFC] AFRU 无数据')
            return []

        # 2.1 过滤已同步的数据（基于 ERZET 时间）
        if latest_erzet and sap_date_from == sap_date_to:
            # 同一天内，只获取时间大于 latest_erzet 的数据
            original_count = len(afru_rows)
            afru_rows = [row for row in afru_rows if row.get('ERZET', '') > latest_erzet]
            filtered_count = original_count - len(afru_rows)
            if filtered_count > 0:
                logger.info(f'[RFC] 过滤已同步数据: {filtered_count} 条 (ERZET <= {latest_erzet})')
        elif latest_erzet and sap_date_from < sap_date_to:
            # 跨天查询：过滤起始日期中时间 <= latest_erzet 的数据
            original_count = len(afru_rows)
            afru_rows = [
                row for row in afru_rows
                if row.get('BUDAT', '') != sap_date_from or row.get('ERZET', '') > latest_erzet
            ]
            filtered_count = original_count - len(afru_rows)
            if filtered_count > 0:
                logger.info(f'[RFC] 过滤起始日期已同步数据: {filtered_count} 条')

        # 3. 收集需要关联的 AUFNR（去重）
        aufnr_set = set(row['AUFNR'] for row in afru_rows if row.get('AUFNR'))
        logger.info(f'[RFC] 需要查询 {len(aufnr_set)} 个工单信息')

        # 4. 批量查询 AFKO（订单头）- 使用 IN 条件批量查询，每批最多 3 个
        afko_map = {}  # AUFNR → {PLNBEZ, GAMNG, AUFPL}
        if aufnr_set:
            aufnr_list = list(aufnr_set)
            afko_fields = ['AUFNR', 'PLNBEZ', 'GAMNG', 'AUFPL']

            # 分批使用 IN 条件查询，每批 3 个（AFKO 表限制）
            batch_size = 3
            for i in range(0, len(aufnr_list), batch_size):
                batch = aufnr_list[i:i+batch_size]
                in_values = ", ".join([f"'{a}'" for a in batch])
                afko_options = [f"AUFNR IN ({in_values})"]
                try:
                    afko_rows = self._rfc_read_table('AFKO', afko_fields, afko_options)
                    for row in afko_rows:
                        afko_map[row['AUFNR']] = row
                except Exception as e:
                    logger.warning(f'[RFC] AFKO IN 条件失败，回退逐条查询: {e}')
                    for aufnr in batch:
                        try:
                            afko_options = [f"AUFNR = '{aufnr}'"]
                            afko_rows = self._rfc_read_table('AFKO', afko_fields, afko_options)
                            for row in afko_rows:
                                afko_map[row['AUFNR']] = row
                        except:
                            pass
            logger.info(f'[RFC] AFKO 查询完成: {len(afko_map)} 个工单')

        # 5. 收集 AUFPL（去重），使用 IN 条件批量查询 AFVC，每批最多 3 个
        aufpl_set = set()
        for row in afko_map.values():
            if row.get('AUFPL'):
                aufpl_set.add(row['AUFPL'])

        afvc_map = {}  # (AUFPL, VORNR) → {LTXA1, ARBPL}
        if aufpl_set:
            aufpl_list = list(aufpl_set)
            afvc_fields = ['AUFPL', 'VORNR', 'LTXA1', 'ARBPL']

            batch_size = 3
            for i in range(0, len(aufpl_list), batch_size):
                batch = aufpl_list[i:i+batch_size]
                in_values = ", ".join([f"'{a}'" for a in batch])
                afvc_options = [f"AUFPL IN ({in_values})"]
                try:
                    afvc_rows = self._rfc_read_table('AFVC', afvc_fields, afvc_options)
                    for row in afvc_rows:
                        key = (row['AUFPL'], row['VORNR'])
                        afvc_map[key] = {
                            'LTXA1': row.get('LTXA1', ''),
                            'ARBPL': row.get('ARBPL', ''),
                        }
                except Exception as e:
                    logger.warning(f'[RFC] AFVC IN 条件失败，回退逐条查询: {e}')
                    for aufpl in batch:
                        try:
                            afvc_options = [f"AUFPL = '{aufpl}'"]
                            afvc_rows = self._rfc_read_table('AFVC', afvc_fields, afvc_options)
                            for row in afvc_rows:
                                key = (row['AUFPL'], row['VORNR'])
                                afvc_map[key] = {
                                    'LTXA1': row.get('LTXA1', ''),
                                    'ARBPL': row.get('ARBPL', ''),
                                }
                        except:
                            pass
            logger.info(f'[RFC] AFVC 查询完成: {len(afvc_map)} 条工序')

        # 6. 收集 PLNBEZ（物料编码），使用 IN 条件批量查询 MAKT，每批 50 个
        matnr_set = set(row.get('PLNBEZ', '') for row in afko_map.values() if row.get('PLNBEZ'))

        makt_map = {}  # MATNR → MAKTX
        if matnr_set:
            matnr_list = list(matnr_set)
            makt_fields = ['MATNR', 'MAKTX']

            # MAKT 表支持更多值，每批 50 个
            batch_size = 50
            for i in range(0, len(matnr_list), batch_size):
                batch = matnr_list[i:i+batch_size]
                in_values = ", ".join([f"'{m}'" for m in batch])
                makt_options = [f"MATNR IN ({in_values})"]
                try:
                    makt_rows = self._rfc_read_table('MAKT', makt_fields, makt_options)
                    for row in makt_rows:
                        makt_map[row['MATNR']] = row.get('MAKTX', '')
                    logger.info(f'[RFC] MAKT 批量查询: {len(batch)} 个物料, 获取 {len(makt_rows)} 条')
                except Exception as e:
                    logger.warning(f'[RFC] MAKT IN 条件失败，回退逐条查询: {e}')
                    for matnr in batch:
                        try:
                            makt_options = [f"MATNR = '{matnr}'"]
                            makt_rows = self._rfc_read_table('MAKT', makt_fields, makt_options)
                            for row in makt_rows:
                                makt_map[row['MATNR']] = row.get('MAKTX', '')
                        except:
                            pass
            logger.info(f'[RFC] MAKT 查询完成: {len(makt_map)} 个物料')

        # 7. 组装最终数据（本地字段结构）
        result = []
        for afru in afru_rows:
            aufnr = afru.get('AUFNR', '')
            afko = afko_map.get(aufnr, {})

            aufpl = afko.get('AUFPL', '')
            vornr = afru.get('VORNR', '')
            afvc_data = afvc_map.get((aufpl, vornr), {})
            process_name = afvc_data.get('LTXA1', '')
            arbpl = afvc_data.get('ARBPL', '')

            plnbez = afko.get('PLNBEZ', '')
            product_name = makt_map.get(plnbez, '')

            # SAP BUDAT 格式 YYYYMMDD → 本地 YYYY-MM-DD
            sap_budat = afru.get('BUDAT', '')
            report_date = f"{sap_budat[:4]}-{sap_budat[4:6]}-{sap_budat[6:8]}" if len(sap_budat) == 8 else sap_budat

            # ERZET 格式 HHMMSS → 开始时间
            erzet = afru.get('ERZET', '')
            if len(erzet) == 6:
                start_time = f"{report_date} {erzet[:2]}:{erzet[2:4]}:{erzet[4:6]}"
            else:
                start_time = None

            result.append({
                'AUFNR': aufnr,
                'MATNR': plnbez,
                'MAKTX': product_name,
                'VORNR': vornr,
                'LTXA1': process_name,
                'WERKS': afru.get('WERKS', ''),
                'ARBPL': arbpl,
                'GAMNG': int(float(afko.get('GAMNG', 0) or 0)),
                'LMNGA': int(float(afru.get('LMNGA', 0) or 0)),
                'XMNGA': int(float(afru.get('XMNGA', 0) or 0)),
                'PERNR': '',
                'SNAME': '',
                'BUDAT': report_date,
                'ERZET': erzet,
                'START_TIME': start_time,
                'MEINS': afru.get('MEINS', ''),
            })

        logger.info(f'[RFC] 报工数据组装完成: {len(result)} 条 ({date_from} ~ {date_to})')
        return result

    # --------------------------------------------------------- fetch_equipment / inventory
    def fetch_equipment(self, date_from: str = None, date_to: str = None) -> list:
        """
        设备数据 - 文档中无对应设备表，暂返回空列表
        """
        logger.info('[RFC] 设备数据暂无对应SAP表，跳过')
        return []

    def fetch_inventory(self) -> list:
        """
        库存数据 - 文档中无对应库存表，暂返回空列表
        """
        logger.info('[RFC] 库存数据暂无对应SAP表，跳过')
        return []


def get_sap_client() -> SAPClientInterface:
    """
    SAP客户端工厂函数

    根据 settings.SAP_CLIENT_TYPE 返回对应的客户端实例。
    默认使用 mock。
    """
    client_type = getattr(settings, 'SAP_CLIENT_TYPE', 'mock')

    if client_type == 'rfc':
        return SAPRFCClient()
    else:
        return SAPMockClient()
