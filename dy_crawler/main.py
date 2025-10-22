from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time
import random


class DouyinAutoReply:
    def __init__(self):
        # 自动使用系统Chrome，无需单独下载ChromeDriver
        self.driver = webdriver.Chrome()
        self.driver.maximize_window()
        self.processed_users = set()

    def start(self, live_url, reply_message):
        """主流程"""
        print("请在浏览器中手动登录抖音账号...")
        self.driver.get("https://www.douyin.com")
        input("请手动登录抖音账号，登录完成后按回车键继续...")

        print("正在进入直播间...")
        self.driver.get(live_url)

        # 持续监控新评论
        self.monitor_comments(reply_message)

    def monitor_comments(self, reply_message):
        """监控直播间评论"""
        print("开始监控直播间评论...")
        while True:
            try:
                # 等待页面加载
                time.sleep(5)

                # 获取页面源码来调试
                print("页面标题:", self.driver.title)

                # 尝试多种可能的选择器
                selectors_to_try = [
                    "[data-e2e='comment-item']",
                    ".comment-item",
                    ".webcast-chatroom___items",
                    "[class*='comment']",
                    "[class*='chat']",
                    "[class*='message']"
                ]

                comments_found = False
                for selector in selectors_to_try:
                    try:
                        comments = self.driver.find_elements(By.CSS_SELECTOR, selector)
                        if comments:
                            print(f"使用选择器 '{selector}' 找到 {len(comments)} 个元素")
                            comments_found = True

                            # 处理评论
                            self.process_comments(comments, reply_message)
                            break
                    except Exception as e:
                        continue

                if not comments_found:
                    print("未找到评论元素，等待重试...")

                # 随机延迟
                time.sleep(random.uniform(3, 6))

            except KeyboardInterrupt:
                print("\n用户中断程序")
                break
            except Exception as e:
                print(f"监控评论时出错: {str(e)}")
                time.sleep(5)

    def process_comments(self, comments, reply_message):
        """处理评论列表"""
        for comment in comments[-10:]:  # 只处理最新的10条
            try:
                # 获取用户信息
                user_info = self.extract_user_info(comment)
                if user_info and user_info['user_id'] not in self.processed_users:
                    print(f"发现新用户: {user_info['username']} (ID: {user_info['user_id']})")

                    # 发送私信
                    if self.send_private_message(user_info['user_id'], reply_message):
                        self.processed_users.add(user_info['user_id'])
                        print(f"已向 {user_info['username']} 发送私信")
                    else:
                        print(f"向 {user_info['username']} 发送私信失败")

            except Exception as e:
                print(f"处理评论时出错: {str(e)}")
                continue

    def extract_user_info(self, comment_element):
        """从评论元素中提取用户信息"""
        try:
            # 获取元素的文本内容
            text = comment_element.text
            print(f"评论内容: {text}")

            # 尝试获取用户链接
            user_links = comment_element.find_elements(By.CSS_SELECTOR, "a")
            for link in user_links:
                href = link.get_attribute('href')
                if href and '/user/' in href:
                    user_id = href.split('/user/')[-1].split('?')[0]
                    username = link.text or f"用户_{user_id[:6]}"
                    return {'user_id': user_id, 'username': username}

            # 如果找不到链接，尝试从文本中提取
            if text:
                # 假设用户名在文本开头
                parts = text.split('：')
                if len(parts) > 1:
                    username = parts[0]
                    user_id = f"extracted_{hash(username) % 10000}"  # 生成临时ID
                    return {'user_id': user_id, 'username': username}

        except Exception as e:
            print(f"提取用户信息时出错: {str(e)}")

        return None

    def send_private_message(self, user_id, message):
        """发送私信"""
        print("send_private_message   ----   " + user_id)
        return
        try:
            # 打开用户主页
            original_url = self.driver.current_url
            self.driver.get(f"https://www.douyin.com/user/{user_id}")
            time.sleep(3)

            # 尝试找到私信按钮
            buttons = self.driver.find_elements(By.CSS_SELECTOR, "button")
            for button in buttons:
                if any(keyword in button.text for keyword in ['私信', '消息', '联系', 'Contact']):
                    button.click()
                    time.sleep(2)
                    break

            # 尝试输入消息
            input_elements = self.driver.find_elements(By.CSS_SELECTOR, "textarea, input[type='text']")
            for input_elem in input_elements:
                if input_elem.is_displayed():
                    input_elem.clear()
                    for char in message:
                        input_elem.send_keys(char)
                        time.sleep(random.uniform(0.03, 0.08))

                    # 尝试发送
                    send_buttons = self.driver.find_elements(By.CSS_SELECTOR, "button")
                    for send_btn in send_buttons:
                        if any(keyword in send_btn.text for keyword in ['发送', 'Send', 'Submit']):
                            send_btn.click()
                            time.sleep(2)
                            break

                    break

            # 返回原页面
            self.driver.get(original_url)
            time.sleep(2)
            return True

        except Exception as e:
            print(f"发送私信时出错: {str(e)}")
            # 尝试返回原页面
            try:
                self.driver.back()
                time.sleep(2)
            except:
                pass
            return False

    def close(self):
        """关闭浏览器"""
        self.driver.quit()


if __name__ == "__main__":
    # 配置参数
    LIVE_URL = input("请输入你的直播间URL: ")
    REPLY_MESSAGE = input("请输入回复消息内容: ")

    # 检查Selenium版本
    try:
        import selenium

        print(f"Selenium版本: {selenium.__version__}")
    except ImportError:
        print("Selenium未安装")
        exit(1)

    # 运行程序
    bot = DouyinAutoReply()
    try:
        bot.start(LIVE_URL, REPLY_MESSAGE)
    except KeyboardInterrupt:
        print("\n程序被用户中断...")
    except Exception as e:
        print(f"程序运行出错: {str(e)}")
    finally:
        bot.close()