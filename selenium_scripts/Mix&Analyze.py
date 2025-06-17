import subprocess
import threading
import time

start_time = time.time()

def file_combine(file_paths):
    output_file = "Combined_Comments.txt"
    with open(output_file, 'w') as outfile:
        for file_path in file_paths:
            with open(file_path, 'r') as infile:
                contents = infile.read()
                outfile.write(contents)
                outfile.write("\n\n")
    print("Files combined successfully.")

def run_script(script_name):
    result = subprocess.run(['python', script_name], capture_output=True, text=True)

if __name__ == "__main__":
    thread1 = threading.Thread(target=run_script, args=('selenium_scripts/Instagram-scraper.py',))
    thread2 = threading.Thread(target=run_script, args=('selenium_scripts/Linkedin-scraper.py',))
    
    thread1.start()
    thread2.start()
    
    thread1.join()
    thread2.join()
    
    file_paths = ["Comments_Instagram.txt", "Comments_Linkedin.txt"]
    file_combine(file_paths)
    
    time.sleep(5)
    MixMain = subprocess.Popen(['python', 'selenium_scripts/MixMain.py'])    

end_time = time.time()
execution_time = end_time - start_time
print("Mix&Analyze time: "+str(execution_time) + " seconds")