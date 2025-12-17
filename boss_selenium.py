#!/usr/bin/python
# -*- coding:utf-8 -*-
# @author  : jhzhong
# @time    : 2023/12/22 8:23
# @function: the script is used to do something.
# @version : V1
import datetime
import random
import time

from selenium import webdriver
from selenium.webdriver.common.by import By
from dbutils import DBUtils

PROXY_POOL = [
    # 在此处填充代理，示例："http://username:password@proxy-host:port" 或 "http://proxy-host:port"
]


def create_browser():
    options = webdriver.EdgeOptions()
    chosen_proxy = None
    if PROXY_POOL:
        chosen_proxy = random.choice(PROXY_POOL)
        options.add_argument(f"--proxy-server={chosen_proxy}")
        print(f"当前使用代理: {chosen_proxy}")
    return webdriver.Edge(options=options)


browser = create_browser()


def reload_with_new_proxy(url):
    global browser
    try:
        browser.quit()
    except Exception:
        pass
    browser = create_browser()
    browser.get(url)
city_map = {
    "北京": ["北京"],
    "上海": ["上海"],
    "广东": ["广州", "深圳", "佛山", "东莞", "珠海"],
    "浙江": ["宁波", "杭州", "温州", "金华", "义乌"],
    "江苏": ["苏州", "无锡", "南京", "南通"],
    "福建": ["厦门", "泉州", "福州"],
    "山东": ["青岛", "烟台", "威海"],
    "天津": ["天津"],
    "海南": ["海口", "三亚"],
    "广西": ["南宁", "北海", "防城港"],
    "重庆": ["重庆"]
}
# 打开 boss 首页
index_url = 'https://www.zhipin.com/?city=100010000&ka=city-sites-100010000'
browser.get(index_url)

# 模拟点击 互联网/AI 展示出岗位分类
show_ele = browser.find_element(by=By.XPATH, value='//*[@id="main"]/div/div[1]/div/div[1]/dl[1]/dd/b')
show_ele.click()

today = datetime.date.today().strftime('%Y-%m-%d')

for i in range(85):
    current_a = browser.find_elements(by=By.XPATH, value='//*[@id="main"]/div/div[1]/div/div[1]/dl[1]/div/ul/li/div/a')[
        i]
    current_category = current_a.find_element(by=By.XPATH, value='../../h4').text
    sub_category = current_a.text
    print("{}正在抓取{}--{}".format(today, current_category, sub_category))
    browser.find_elements(by=By.XPATH, value='//*[@id="main"]/div/div[1]/div/div[1]/dl[1]/div/ul/li/div/a')[i].click()
    # 模拟滑动页面
    browser.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    time.sleep(10)
    # 模拟滑动页面
    browser.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    job_detail = browser.find_elements(by=By.XPATH,
                                       value='//*[@id="wrap"]/div[2]/div[2]/div/div[1]/div[2]/ul/li')
    for job in job_detail:
        # 获取数据库连接
        db = DBUtils('localhost', 'root', '123456', 'spider_db')
        # 岗位名称
        try:
            job_title = job.find_element(by=By.XPATH, value="./div[1]/a/div[1]/span[1]").text.strip()
        except:
            continue
        # 工作地址
        job_location = job.find_element(by=By.XPATH, value="./div[1]/a/div[1]/span[2]/span").text.strip()
        # 企业名称
        job_company = job.find_element(by=By.XPATH, value="./div[1]/div/div[2]/h3/a").text.strip()
        # 行业类型
        job_industry = job.find_element(by=By.XPATH, value="./div[1]/div/div[2]/ul/li[1]").text.strip()
        # 融资情况
        job_finance = job.find_element(by=By.XPATH, value="./div[1]/div/div[2]/ul/li[2]").text.strip()
        try:
            # 企业规模
            job_scale = job.find_element(by=By.XPATH, value="./div[1]/div/div[2]/ul/li[3]").text.strip()
        except:
            job_scale = "无"
        try:
            # 企业福利
            job_welfare = job.find_element(by=By.XPATH, value="./div[2]/div").text.strip()
        except:
            job_welfare = '无'
        # 薪资范围
        job_salary_range = job.find_element(by=By.XPATH, value="./div[1]/a/div[2]/span[1]").text.strip()
        # 工作年限
        job_experience = job.find_element(by=By.XPATH, value="./div[1]/a/div[2]/ul/li[1]").text.strip()
        # 学历要求
        job_education = job.find_element(by=By.XPATH, value="./div[1]/a/div[2]/ul/li[2]").text.strip()
        # 技能要求
        try:
            job_skills = ','.join(
                [skill.text.strip() for skill in job.find_elements(by=By.XPATH, value="./div[2]/ul/li")])
        except:
            job_skills = '无'
        province = ''
        city = job_location.split('·')[0]
        for p, cities in city_map.items():
            if city in cities:
                province = p
                break
        print(current_category, sub_category, job_title, province, job_location, job_company, job_industry, job_finance,
              job_scale, job_welfare, job_salary_range, job_experience, job_education, job_skills)
        # 保存到 MySQL 数据库
        db.insert_data(
            "insert into job_info(category, sub_category,job_title,province,job_location,job_company,job_industry,job_finance,job_scale,job_welfare,job_salary_range,job_experience,job_education,job_skills,create_time) values(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
            args=(
                current_category, sub_category, job_title, province, job_location, job_company, job_industry,
                job_finance,
                job_scale, job_welfare, job_salary_range, job_experience, job_education, job_skills, today))
        db.close()
    try:
        # 退回到首页
        browser.back()
        # 模拟点击 互联网/AI 展示出岗位分类
        show_ele = browser.find_element(by=By.XPATH, value='//*[@id="main"]/div/div[1]/div/div[1]/dl[1]/dd/b')
        show_ele.click()
    except:
        reload_with_new_proxy(index_url)
        # 模拟点击 互联网/AI 展示出岗位分类
        show_ele = browser.find_element(by=By.XPATH, value='//*[@id="main"]/div/div[1]/div/div[1]/dl[1]/dd/b')
        show_ele.click()
time.sleep(10)
