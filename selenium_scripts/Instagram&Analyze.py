from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
from selenium.webdriver.chrome.options import Options
import os
import subprocess

def check_for_termination_signal():
    if os.path.exists('terminate.txt'):
        browser.quit()
        exit()

# Remove termination signal file if it exists
if os.path.exists('terminate.txt'):
    os.remove('terminate.txt')

start_time = time.time()
chrome_options = Options()
chrome_options.add_argument("--headless")
chrome_options.add_argument("--disable-gpu")
chrome_options.add_argument("--no-sandbox")

service = Service(executable_path="selenium_scripts/chromedriver.exe")
browser = webdriver.Chrome(service=service, options=chrome_options)

def wait_for_element(locator, timeout=10):
    return WebDriverWait(browser, timeout).until(EC.presence_of_element_located(locator))

def wait_for_elements(locator, timeout=10):
    return WebDriverWait(browser, timeout).until(EC.presence_of_all_elements_located(locator))

userData = open('UserDatas.txt' ,"r",encoding='utf-8').read().split("\n")
AccountURL = userData[0]
Email = userData[1]
Password = userData[2]
PostNum = int(userData[3])

browser.get("https://www.instagram.com/accounts/login/")
browser.maximize_window()
check_for_termination_signal()  # Check for termination signal
try:
    email = wait_for_element((By.XPATH, "//*[@id='loginForm']/div/div[1]/div/label/input"))
    password = wait_for_element((By.XPATH, "//*[@id='loginForm']/div/div[2]/div/label/input"))
    
    email.send_keys(Email)
    password.send_keys(Password)
    
    check_for_termination_signal()  # Check for termination signal
    login_button = wait_for_element((By.XPATH, "//*[@id='loginForm']/div/div[3]/button"))
    login_button.click()
    time.sleep(12)

    profile_link = AccountURL
    browser.get(profile_link)
    check_for_termination_signal()  # Check for termination signal
    
    time.sleep(3)

    try:
        all_posts = wait_for_elements((By.CLASS_NAME, "_aagw"))
        all_posts[1].click()
        time.sleep(3)
    except:
        print("There is not enough or no posts")
    comment_list = []

    for i in range(1, PostNum):  # Number of posts to take comments from
        check_for_termination_signal()  # Check for termination signal
        
        try:
            post_comment_scroll = wait_for_element((By.CLASS_NAME, "x78zum5.xdt5ytf.x1iyjqo2.xs83m0k.x2lwn1j.x1odjw0f.x1n2onr6.x9ek82g.x6ikm8r.xdj266r.x11i5rnm.x4ii5y1.x1mh8g0r.xexx8yu.x1pi30zi.x18d9i69.x1swvt13"))
            time.sleep(3)
        except:
            break    
        
        for k in range(1, 10):
            try:
                browser.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight", post_comment_scroll)
                more_button = wait_for_elements((By.CLASS_NAME, "_abl-"))
                more_button[3].click()
                time.sleep(1)
            except:
                break
        
        try:
            post_content = wait_for_elements((By.CLASS_NAME, "_ap3a._aaco._aacu._aacx._aad7._aade"))
        except:
            break

        for comments in post_content:
            commentlist = comments.text.split('\n')
            for check in commentlist:
                if_word = check.split(" ")
                if len(if_word) == 1:
                    commentlist.remove(check)
                    
            comment_list.append(' '.join(commentlist))
            for empty in comment_list:
                if empty == '':
                    comment_list.remove(empty)

        try:
            next_button = wait_for_elements((By.CLASS_NAME, "_abl-"))
            next_button[1].click()
            time.sleep(2)
        except:
            break

    with open("Comments_Instagram.txt", "w", encoding="UTF-8") as file:
        for comment in comment_list:
            file.write(comment + "\n")
finally:
    browser.quit()


Analyze_process = subprocess.Popen(['python', 'selenium_scripts/InstagramMain.py'])


end_time = time.time()
execution_time = end_time - start_time
print(str(execution_time) + " seconds")
