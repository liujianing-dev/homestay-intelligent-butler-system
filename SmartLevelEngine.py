import mysql.connector
import os
import json
from dotenv import load_dotenv

load_dotenv()

def calculate_membership_benefit(spent_money, stay_count):
    """
    大厂级判定引擎：输入消费金额和入住次数，输出等级及积分倍率
    """
    try:
        #1.连接数据库
        db=mysql.connector.connect(
            host=os.getenv("DB_HOST"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME")
        )
        cursor=db.cursor(dictionary=True)

        # 1. 核心商业策略：按金额降序排列，确保从最高等级开始匹配
        cursor.execute("SELECT * FROM level_rules ORDER BY threshold_money DESC")
        rules = cursor.fetchall()

        # 2. 初始化默认状态（兜底方案）
        final_level = "普通会员"
        multiplier = 1.0
        applied_perks={}

        # 3. 线性扫描算法（大厂标准判定流程）
        for rule in rules:
            # 💡 逻辑重点：必须同时满足金额和次数！
            if spent_money >= rule['threshold_money'] and stay_count >= rule['min_stay']:
                final_level = rule['level_name']
                multiplier = rule['points_ratio']

                raw_perks=rule.get('perks_json')
                if raw_perks:
                    applied_perks = json.loads(raw_perks)  #变成python字典
                break # 一旦命中当前最高档位，立即停止，不再往下看低等级

        return {
            "level": final_level,
            "multiplier": float(multiplier),
            "points_earned": spent_money * float(multiplier), # 计算本次应得积分
            "perks": applied_perks  # 返回整个权益包
        }

    except Exception as e:
        print(f"❌ 引擎报警：{e}")
        return None
    finally:
        if db: db.close()

# --- 🎯 模拟测试：假设张三花了 2500 元，住了 3 次 ---
result = calculate_membership_benefit(9000, 12)

if result:
    print(f"--- 白格美宿智能管家判定结果 ---")
    print(f"会员等级：{result['level']}")
    print(f"积分倍率：{result['multiplier']}x")
    print(f"本次消费获得积分：{result['points_earned']}")
    print(f"【判定成功】等级：{result['level']}")
    # 尝试读取 JSON 里的特定权益
    gift = result['perks'].get('gift', '无赠品')
    checkout = result['perks'].get('late_checkout', '正常退房')

    print(f"🎁 专属赠品：{gift}")
    print(f"⏰ 特权服务: 延迟退房{checkout}")