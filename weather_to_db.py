import requests
import os
from dotenv import load_dotenv
import mysql.connector

load_dotenv()

#1.获取天气数据
def get_weather():
    MY_KEY=os.getenv("AMAP_KEY")
    CITY_CODE="410324"
    url=f"https://restapi.amap.com/v3/weather/weatherInfo?key={MY_KEY}&city={CITY_CODE}"
    response=requests.get(url)
    data=response.json()

    if data["status"]=="1": #1代表响应成功
        return data["lives"][0]
    return None
#2.存入数据库
def save_to_db(weather_info):
    try:
        #----重点手搓内容：建立连接-----
        db=mysql.connector.connect(
            host=os.getenv("DB_HOST"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME"),
        )
        #创建游标 cursor=游标=操作数据库的手
        cursor=db.cursor()
        #---【重点手搓内容：编写SQL语句】----
        # 这里的 %s 是占位符，防止 SQL 注入（安全习惯）
        sql="""
        INSERT INTO price_history (record_date, actual_price, weather, temperature)
        VALUES (CURDATE(), %s, %s, %s)
        """
        #假设今天的基础房价是 288 元
        values=(288.00, weather_info['weather'], int(weather_info['temperature']))
        #把数据塞进数据据库
        cursor.execute(sql, values)

        # --- 【生死攸关：提交事务】 ---提交事务数据才能真正保存
        db.commit()
        print(f"✅ 成功！已将今日天气({weather_info['weather']} {weather_info['temperature']}°C)存入数据库。")
    except Exception as e:
        print(f"❌ 存入失败，原因：{e}")
    finally:
        if 'db' in locals() and db.is_connected():
            #必须关闭防止数据库连接泄露
            cursor.close()
            db.close()
# 执行
info = get_weather()
if info:
    save_to_db(info)