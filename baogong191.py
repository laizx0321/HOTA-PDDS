# -*- coding: utf-8 -*-
from pyrfc import Connection
from datetime import datetime
import pandas as pd
import logging

SAP_CONFIG = {
    "user": "h11974",
    "passwd": "Hota@20261313",
    "client": "100",
    "ashost": "192.168.202.40",
    "sysnr": "00",
    "lang": "ZH",
    "trace": "0"
}

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(message)s")
logger = logging.getLogger(__name__)


def get_daily_confirm_orders():
    today = datetime.now().strftime("%Y%m%d")
    conn = None
    try:
        conn = Connection(**SAP_CONFIG)
        logger.info("✅ SAP连接成功")

        # 1. 筛选条件（报工日期=今日）
        options = [{"TEXT": f"BUDAT = '{today}'"}]

        # 2. 调用RFC_READ_TABLE获取原始数据（添加DELIMITER=|，按分隔符拼接返回）
        fields = [
            {"FIELDNAME": "BUDAT"},  # 报工日期
            {"FIELDNAME": "WERKS"},  # 工厂
            {"FIELDNAME": "AUFNR"},  # 工单号
            {"FIELDNAME": "LMNGA"}   # 产量
        ]
        result = conn.call(
            "RFC_READ_TABLE",
            QUERY_TABLE="AFRU",
            OPTIONS=options,
            FIELDS=fields,
            DELIMITER="|",  # 指定分隔符为 |
            ROWSKIPS=0,
            ROWCOUNT=10000
        )

        logger.info(f"📝 今日筛选返回总行数：{len(result.get('DATA', []))}")
        data = []
        if result.get("DATA"):
            # 打印前5行原始数据（验证分隔符效果）
            print("\n========== SAP返回的前5行原始数据（带分隔符） ==========")
            for i in range(min(5, len(result["DATA"]))):
                raw_row = result["DATA"][i]["WA"]
                print(f"第{i + 1}行原始数据：{raw_row}")
                print("-------------------------------------------")
            print("===========================================\n")

            # 3. （按 | 分隔符拆分）
            for row in result["DATA"]:
                wa = row["WA"].strip()
                # 按 | 拆分字段（日期|工厂|工单号）
                parts = wa.split("|")
                # 容错处理：确保拆分后有3个字段（避免数据异常）
                if len(parts) >= 3:
                    date_part = parts[0].strip()       # 分隔符第1段：日期
                    factory_part = parts[1].strip()    # 分隔符第2段：工厂
                    num_part = parts[2].strip()        # 分隔符第3段：数量
                    order_id_raw = parts[3].strip()    # 分隔符第4段：原始工单号

                    # 工单号去除前面两个0（核心需求不变）
                    order_id_clean = order_id_raw[2:] if len(order_id_raw) >= 2 else order_id_raw

                    data.append({
                        "报工日期": date_part,
                        "工厂": factory_part,
                        "数量": num_part,
                        "工单号": order_id_clean  # 去前两位0后的工单号
                    })

            # 打印解析后的前5行数据（验证去0效果）
            print("========== 解析后的前5行数据（工单号去前两位0） ==========")
            for i in range(min(5, len(data))):
                parsed_row = data[i]
                print(f"第{i + 1}行解析数据：")
                for key, value in parsed_row.items():
                    print(f"  {key}：{value}")
                print("-------------------------------------------")
            print("======================================\n")

            # 4. 导出Excel（列顺序：报工日期、工厂、工单号）
            file_name = f"D:\\desk\\SAP当日报工工单_{today}.xlsx"
            df = pd.DataFrame(data)[["报工日期", "工厂", "工单号"]]
            df.to_excel(file_name, index=False, engine="openpyxl")
            logger.info(f"✅ 成功导出 {len(data)} 条数据 → {file_name}")
        else:
            logger.warning("⚠️ 今日无报工数据")

        return data

    except Exception as e:
        logger.error(f"❌ 错误详情：{str(e)}", exc_info=True)
        return []
    finally:
        if conn:
            conn.close()
            logger.info("🔌 SAP连接已关闭")


if __name__ == "__main__":
    get_daily_confirm_orders()