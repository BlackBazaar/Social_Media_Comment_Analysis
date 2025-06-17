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

# Set up Chrome options
chrome_options = Options()
chrome_options.add_argument("--headless")
chrome_options.add_argument("--disable-gpu")
chrome_options.add_argument("--no-sandbox")

service = Service('selenium_scripts/chromedriver.exe')
browser = webdriver.Chrome(service=service, options=chrome_options)

def wait_for_element(locator, timeout=10):
    return WebDriverWait(browser, timeout).until(EC.presence_of_element_located(locator))

def wait_for_elements(locator, timeout=10):
    return WebDriverWait(browser, timeout).until(EC.presence_of_all_elements_located(locator))

#User Datas
userData = open('UserDatas.txt' ,"r",encoding='utf-8').read().split("\n")
AccountURL = userData[0]
Email = userData[1]
Password = userData[2]
PostNum = int(userData[3])


browser.get("https://www.linkedin.com/login")
time.sleep(2)
browser.maximize_window()
check_for_termination_signal()  # Check for termination signal
try:
    email = wait_for_element((By.XPATH, "/html/body/div/main/div[2]/div[1]/form/div[1]/input"))
    password = wait_for_element((By.XPATH, "/html/body/div/main/div[2]/div[1]/form/div[2]/input"))
    
    email.send_keys(Email) #You need to put your email here
    password.send_keys(Password) #You need to put your password here
    
    check_for_termination_signal()  # Check for termination signal
    login_button = wait_for_element((By.XPATH, "/html/body/div/main/div[2]/div[1]/form/div[3]/button"))
    login_button.click()
    time.sleep(12)

    profile_link = AccountURL
    browser.get(profile_link)
    check_for_termination_signal()  # Check for termination signal
    
    time.sleep(5)
    try:
        see_all_posts = wait_for_element((By.CLASS_NAME, "artdeco-button.org-view-button.artdeco-button--tertiary.artdeco-button--2.artdeco-button--muted.artdeco-button--icon-right.artdeco-button--fluid.full-width"))
        see_all_posts.click()                               
        time.sleep(3)
    except:
        try:
            see_all_posts = wait_for_element((By.CLASS_NAME, "app-aware-link.profile-creator-shared-content-view__footer-action.artdeco-button.artdeco-button--muted.artdeco-button--icon-right.artdeco-button--3.artdeco-button--fluid.artdeco-button--tertiary"))
            see_all_posts.click()                               
            time.sleep(3)
        except:
                print("not enaugh or no posts")
         

    for j in range(1,10):
                scrollable_element = wait_for_element((By.XPATH, "/html"))
                browser.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight", scrollable_element)
                time.sleep(2)
    try:
        scrollable_element = wait_for_element((By.XPATH, "/html"))
        browser.execute_script("arguments[0].scrollTop = 0", scrollable_element)
        time.sleep(2)
    except:
         print("not enaugh or no posts")
    try:
        comments_button = wait_for_elements((By.CSS_SELECTOR, "div.social-details-social-counts > div > div > ul > li.social-details-social-counts__item.social-details-social-counts__comments.social-details-social-counts__item--right-aligned > button"))
        time.sleep(2)
    except:
         print("not enaugh or no posts")
    try:     
        for i in range(1,PostNum):  # We only take odd numbers because we have elements at even part that we don't want to press.
                                # We take 10 posts if we make from 1 to 20 we have to start from odd number.
            check_for_termination_signal()
            for j in range(0,8): 
                comments_button[i].click()
                time.sleep(1)
            time.sleep(2)

        comments = wait_for_elements((By.CLASS_NAME,"comments-comment-item__main-content.feed-shared-main-content--comment.t-14.t-black.t-normal"))
        with open("Comments_Linkedin.txt", "w", encoding="UTF-8") as file:
            for comment in comments:
                file.write(comment.text + "\n")        
    except:
         print("not enaugh or no posts")



    
finally:
    browser.quit()

Analyze_process = subprocess.Popen(['python', 'selenium_scripts/LinkedinMain.py'])

end_time = time.time()

execution_time = end_time - start_time

print("Linkedin&Analyze time: "+str(execution_time) + " seconds")