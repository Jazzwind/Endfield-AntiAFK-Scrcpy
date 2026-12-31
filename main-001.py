"""---copyright---
Author: Jazzwind
"""
import cv2
import pyautogui as pag
import pyperclip
import time
from datetime import datetime, timedelta
import datetime as dt_module
import numpy as np
import os
import sys
import threading
import pygetwindow as pgw
from pynput.mouse import Button, Controller
import subprocess
from itertools import cycle
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import io
# 强制设置标准输出为 UTF-8，解决终端乱码
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

"""---Instruction---
001: 自动点击“育苗”

"""

class TaskManager: 
    # 类封装，脚本自动执行内容

    def __init__(self, program_start_time, current_path, pic_dir, log_dir, window_position, window_size):
        self.program_start_time = program_start_time
        self.current_path = current_path
        self.pic_dir = pic_dir
        self.log_dir = log_dir
        self.window_position = window_position
        self.window_size = window_size
        self.pause_event = threading.Event()
        self.pause_event.set() # 初始化为非暂停状态
        self.event_not_in_battle = threading.Event()
        self.event_not_in_battle.set() # 初始化为非暂停状态。设置为True。.clear()设置成False

    def routine(self):
        # 点击 育苗
        cordinate_click = self.get_xy('育苗')
        auto_click(cordinate_click)

        timer_main_loop = 0
        while True:
            if self.pause_event.is_set():
                loop_start_time = datetime.now()

                cordinate_click = self.get_xy('收获', timeOut = timedelta(seconds=30))
                if not self.pause_event.is_set():
                    continue  # 如果在 `get_xy` 后 pause_event 被设置，跳过后续操作
                auto_click(cordinate_click)

                time.sleep(80) # 等待收获动画等
                
                cordinate_click = self.get_xy('育苗', timeOut = timedelta(seconds=30))
                if not self.pause_event.is_set():
                    continue
                auto_click(cordinate_click)


                current_time_str = time.strftime("%Y-%m-%d %H:%M:%S",time.localtime())
                loop_end_time = datetime.now()


                log_str = "当前时间"+str(current_time_str)+"。"
                append_to_file(os.path.join(self.log_dir, '.txt'),log_str+'\n') # 添加log
                print(log_str)

                time.sleep(1020) # 17分钟=1020秒
                
            else:
                if np.mod(timer_main_loop,60) == 0:
                    log_str = "Main loop paused... Current time:"+str(time.strftime("%Y-%m-%d %H:%M:%S",time.localtime()))
                    append_to_file(os.path.join(self.log_dir, '.txt'),log_str+"\n")
                    print(log_str)
                timer_main_loop += 1
                time.sleep(1)



    def restart_game(self):
        time.sleep(1)
        #region ---重启游戏---
        # 进多任务
        pag.moveTo(self.window_position[0] + 0.5 * self.window_size[0], 
                self.window_position[1] + 0.98 * self.window_size[1], 
                duration=0.1)
        pag.middleClick() # 先回主页，确保多任务顺利打开
        time.sleep(1)
        pag.mouseDown(button='left')
        pag.moveTo(self.window_position[0] + 0.5 * self.window_size[0], 
                self.window_position[1] + 0.5 * self.window_size[1], 
                duration=0.2)
        time.sleep(0.1)
        pag.mouseUp(button='left')

        # 手动划掉任务栏，关闭程序
        pag.moveTo(self.window_position[0] + 0.5 * self.window_size[0], 
                self.window_position[1] + 0.75 * self.window_size[1])
        pag.mouseDown()
        pag.moveTo(self.window_position[0] + 0.5 * self.window_size[0], 
                self.window_position[1] + 0.2 * self.window_size[1], 
                duration=0.1)
        pag.mouseUp()

        # 等待10秒
        time.sleep(2)

        # 打开游戏
        cordinate_click = self.get_xy('button_ptcgp_app')
        auto_click(cordinate_click)

        # 点击标题页面
        time.sleep(3)
        cordinate_click = self.get_xy('button_ptcgp_title_page')
        auto_click(cordinate_click)

        cordinate_click = self.get_xy('button_ok',timeOut=timedelta(seconds=15))
        auto_click(cordinate_click)

        cordinate_click = self.get_xy('button_no',timeOut=timedelta(seconds=15))
        auto_click(cordinate_click)

        cordinate_click = self.get_xy('button_return',timeOut=timedelta(seconds=15))
        auto_click(cordinate_click)

        cordinate_click = self.get_xy('button_ok',timeOut=timedelta(seconds=15))
        auto_click(cordinate_click)
        #endregion

    def get_xy(self, template, timeOut = timedelta(minutes=1, seconds=30), whole_screen=True):

        start_time = datetime.now()
        # current_time = datetime.now()
        # time_delta = current_time - start_time
        # print(time_delta,current_time)

        # while time_delta <= timedelta(minutes=2,seconds=30):
        while (datetime.now() - start_time) <= timeOut:            
            thread_name = threading.current_thread().name
            if thread_name == "MainLoopThread":
                # 主线程中需要判断是否暂停
                # print(f"Thread: {threading.current_thread().name}, pause_event: {self.pause_event.is_set()}, event_not_in_battle: {self.event_not_in_battle.is_set()}") # debug
                if not self.pause_event.is_set() and self.event_not_in_battle.is_set():
                    # and not event_not_in_battle.is_set()
                    print("Paused during get_xy for MainLoopThread.")
                    # print(not self.pause_event.is_set()) # debug
                    # print(not self.event_not_in_battle.is_set()) # debug
                    # print(not self.pause_event.is_set() and not self.event_not_in_battle.is_set()) # debug
                    return (pag.position())  # 原地点一下


            # current_time = datetime.now()
            # time_delta = current_time - start_time
            # print(time_delta,current_time)

            img_screenshot = None
            while img_screenshot is None:
            # 保存截图到当前目录的pic文件夹下
                screenshot_path = os.path.join(self.pic_dir, '[log]screenshot.png')
                pag.screenshot(screenshot_path,(self.window_position[0],self.window_position[1],self.window_size[0],self.window_size[1])) # 研究为什么只截图窗口部分会匹配不对 
                # 因为原本的img_match是根据全屏的0,0来定位的。但是用窗口后，计算得到的位置，并不是全屏的位置，需要加上窗口对应的坐标数值。
                img_screenshot = cv2.imread(screenshot_path)

            template_path = os.path.join(self.pic_dir, f'{template}.png')
            # img_template = cv2.imread(template_path)
            img_template = cv2.imdecode(np.fromfile(template_path, dtype=np.uint8), cv2.IMREAD_COLOR) # 解决路径中有中文时，cv2.imread无法读取的问题。改成先用numpy读取成字节流，再解码成图像。

            best_match_mid = self.img_match(img_screenshot, img_template, template)
            if best_match_mid:
                return best_match_mid

        log_str = f'超时，鼠标原地点击一次。寻找目标: {template}，当前时间'+str(time.strftime("%Y-%m-%d %H:%M:%S",time.localtime()))
        append_to_file(os.path.join(self.log_dir, '.txt'),log_str+"\n") # 添加log    
        print(log_str)
        return (pag.position()) # 原地点一下

    def img_match(self, img_screenshot, img_template, template):
        # 设定一个相似度阈值，比如0.8
        threshold = 0.8
        
        # 尝试多个缩放比例
        scale_factors = [1.0, 1.05, 1.10, 1.15, 0.95, 0.90, 0.80, 0.75, 0.70]  # 添加适当的缩放比例
        best_match_val = 0
        best_match_mid = None

        for scale in scale_factors:
            # 根据比例缩放模板
            # img_template = cv2.imread(f"./pic/{template}.png")
            scaled_template = cv2.resize(img_template, (0, 0), fx=scale, fy=scale)
            # print(threading.current_thread().name, scaled_template.shape) # debug
            height, width, channel = scaled_template.shape
            # height, width = scaled_template.shape # debug，不知道为什么有的时候3个报错，有的时候2个报错。彩色图像是3，灰白图像是2个参数。因为前面debug把彩色图像转成灰白了，所以3个报错。但是应该是一般是彩色图像所以是3个。
            
            # 进行模板匹配
            result = cv2.matchTemplate(img_screenshot, scaled_template, cv2.TM_CCOEFF_NORMED) # cv2.TM_CCOEFF_NORMED 全屏截图寻找时好用
            min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
            
            if max_val > best_match_val:  # 更新最佳匹配结果
                best_match_val = max_val
                best_match_mid = (int(self.window_position[0] + max_loc[0] + width / 2), int(self.window_position[1] +max_loc[1] + height / 2))

            if best_match_val >= threshold:
                best_match_pic_log_path = os.path.join(self.pic_dir+"/log/"+datetime.now().strftime("%Y_%m_%d_%H_%M_%S.png"))
                pag.screenshot(best_match_pic_log_path,(self.window_position[0] +max_loc[0], self.window_position[1]+max_loc[1], width, height))
                
                log_str = f"找到最佳相似度，当前最佳相似度为{best_match_val:.2f}，缩放比例为"+str(scale)+f"。寻找目标: {template}，当前时间"+str(time.strftime("%Y-%m-%d %H:%M:%S",time.localtime()))
                append_to_file(os.path.join(self.log_dir, '.txt'), log_str+"\n")
                print(log_str)
                return best_match_mid  # 找到满足阈值的匹配

        
        log_str = f"相似度不足，当前最佳相似度为{best_match_val:.2f}，寻找目标: {template}"+"。当前时间"+str(time.strftime("%Y-%m-%d %H:%M:%S",time.localtime()))
        append_to_file(os.path.join(self.log_dir, '.txt'),log_str+"\n")
        if threading.current_thread().name == 'DebugMissionThread':
            print(log_str)
        # print(log_str)
        return None

    def scroll_screen(self, scroll_start, scroll_end, scroll_time=1):
        # ---识别并滚动屏幕---
        cordinate_scroll_start = self.get_xy(scroll_start) 
        cordinate_scroll_end = self.get_xy(scroll_end) 
        pag.moveTo(cordinate_scroll_start)
        pag.mouseDown()
        pag.moveTo(cordinate_scroll_end, duration=1)
        time.sleep(0.5)
        pag.mouseUp()
        time.sleep(1) # 滚动后可能还有滑动动画 # 每次滚动完，停，就不会有滑动动画了

def append_to_file(filename, content):
    with open(filename, "a", encoding="utf-8") as file:
        file.write(content)

def auto_click(cordinate_click):
    if cordinate_click[0] > 0 and cordinate_click[1] > 0:
        pag.moveTo(cordinate_click[0], cordinate_click[1], duration=0.1)
    else:
        print("Invalid coordinates, skipping move.")
    # pag.moveTo(cordinate_click[0],cordinate_click[1],duration=0.1)
    pag.click()
    screen_width, screen_height = pag.size()
    pag.moveTo(screen_width/2,screen_height/2)
    time.sleep(1)

def scheduler(task_manager):
    # 调度器函数
    while True:
        now = datetime.now()
        
        # --- 新增：每隔17分钟点击“育苗” ---
        if (now - last_nursery_time) >= timedelta(minutes=17):
            log_str = "Triggering Nursery task (17 min interval)... 当前时间: " + now.strftime("%Y-%m-%d %H:%M:%S")
            append_to_file(os.path.join(task_manager.log_dir, '.txt'), log_str + "\n")
            print(log_str)

            # 暂停主循环，防止鼠标冲突
            task_manager.pause_event.clear() 
            
            try:
                # 执行育苗点击
                task_manager.routine() 
            except Exception as e:
                print(f"育苗任务出错: {e}")
            
            # 恢复主循环
            task_manager.pause_event.set()
            
            # 更新上次执行时间
            last_nursery_time = datetime.now()

            # time.sleep(60) # 不需要了，因为一定会过这个时间

        #region ---特殊状态检测+重启---
        # current_status, button_mid = status_checker(task_manager)
        # print(current_status, button_mid) # debug
        # if current_status:
        #     # TODO 改成另外两个特殊状态时不检测是否卡住
        #     time.sleep(180) # 等待一会，以便double check确实是卡住了
        #     current_status_double_check, button_mid_double_check = status_checker(task_manager)
        #     if current_status_double_check:
        #         task_manager.pause_event.clear()
        #         log_str = '检测到特殊状态：'+current_status+' 再次检测：'+current_status_double_check
        #         append_to_file(os.path.join(task_manager.log_dir, '.txt'),log_str+"\n")
        #         print(log_str)
        #         time.sleep(10)

        #         # print(current_status, button_mid) # debug
        #         # auto_click(button_mid_double_check) # 直接改成重启软件好了。或者是写多个if状态，根据template_list来判断当前到底卡哪里了

        #         #region ---重启游戏---
        #         # 进多任务
        #         pag.moveTo(task_manager.window_position[0] + 0.5 * task_manager.window_size[0], 
        #                 task_manager.window_position[1] + 0.98 * task_manager.window_size[1], 
        #                 duration=0.1)
        #         pag.middleClick() # 先回主页，确保多任务顺利打开
        #         time.sleep(1)
        #         pag.mouseDown(button='left')
        #         pag.moveTo(task_manager.window_position[0] + 0.5 * task_manager.window_size[0], 
        #                 task_manager.window_position[1] + 0.5 * task_manager.window_size[1], 
        #                 duration=0.2)
        #         time.sleep(0.1)
        #         pag.mouseUp(button='left')

        #         # 手动划掉任务栏，关闭程序
        #         pag.moveTo(task_manager.window_position[0] + 0.5 * task_manager.window_size[0], 
        #                 task_manager.window_position[1] + 0.75 * task_manager.window_size[1])
        #         pag.mouseDown()
        #         pag.moveTo(task_manager.window_position[0] + 0.5 * task_manager.window_size[0], 
        #                 task_manager.window_position[1] + 0.2 * task_manager.window_size[1], 
        #                 duration=0.1)
        #         pag.mouseUp()

        #         # 等待10秒
        #         time.sleep(10)

        #         # 打开游戏
        #         start_time = datetime.now()
        #         cordinate_click = get_xy('button_ptcgp_app',start_time,  task_manager.current_path, task_manager.pic_dir, task_manager.log_dir, task_manager.count_battle_solo, task_manager.pause_event)
        #         auto_click(cordinate_click)

        #         # 点击标题页面
        #         time.sleep(3)
        #         start_time = datetime.now()
        #         cordinate_click = get_xy('button_ptcgp_title_page',start_time,  task_manager.current_path, task_manager.pic_dir, task_manager.log_dir, task_manager.count_battle_solo, task_manager.pause_event)
        #         auto_click(cordinate_click)
        #         #endregion

        #         #region ---进单人对战-初级
        #         # 点击 对战模式
        #         time.sleep(15)
        #         start_time = datetime.now()
        #         cordinate_click = get_xy('button_page_battle',start_time,  task_manager.current_path, task_manager.pic_dir, task_manager.log_dir, task_manager.count_battle_solo, task_manager.pause_event)
        #         auto_click(cordinate_click)

        #         # 进单人模式
        #         start_time = datetime.now()
        #         cordinate_click = get_xy('button_battle_solo',start_time,  task_manager.current_path, task_manager.pic_dir, task_manager.log_dir, task_manager.count_battle_solo, task_manager.pause_event)
        #         auto_click(cordinate_click)

        #         # 点击等级的单人对战
        #         start_time = datetime.now()
        #         cordinate_click = get_xy(self.solo_mode,start_time,  task_manager.current_path, task_manager.pic_dir, task_manager.log_dir, task_manager.count_battle_solo, task_manager.pause_event)
        #         auto_click(cordinate_click)

        #         # 完成，等待刷刷刷脚本自动运行
        #         #endregion
                
        #         task_manager.pause_event.set()
        #     else:
        #         print('误判！')

        #endregion

        time.sleep(1) # 每秒判断一次

def status_checker(task_manager):      
    screenshot_path = os.path.join(task_manager.pic_dir, '[log]screenshot_status_checker.png')
    pag.screenshot(screenshot_path,(task_manager.window_position[0],task_manager.window_position[1],task_manager.window_size[0],task_manager.window_size[1]))
    img_screenshot = cv2.imread(screenshot_path)

    
    template_list = [
        'ptcgp_date_change_01', # OK按钮
        'button_ptcgp_app', # 未打开游戏
        'button_ptcgp_title_page', # 标题页面
        'button_tap_to_proceed', # 点击来继续
        'button_next'] # 继续按钮
    for template in template_list:
        template_path = os.path.join(task_manager.pic_dir, f'{template}.png')
        img_template = cv2.imread(template_path)
        
        best_match_mid = task_manager.img_match(img_screenshot, img_template, template)


        if best_match_mid:
            return template, best_match_mid
    
    return None, None

def get_window_position(log_dir, window_name):
    # # 获取所有窗口标题
    # windows = pgw.getAllTitles()
    # print("所有窗口标题:", windows)

    # 获取特定窗口
    window = pgw.getWindowsWithTitle(window_name)[0]  # 以标题部分匹配，如'Endfield'

    # 获取窗口的位置和大小
    log_str = "窗口左上角坐标: "+str(window.topleft) # 左上角坐标
    append_to_file(os.path.join(log_dir, '.txt'),log_str+"\n")
    print(log_str)

    log_str = "窗口大小: "+str(window.size) # 宽度和高度
    append_to_file(os.path.join(log_dir, '.txt'),log_str+"\n")
    print(log_str)

    log_str = "窗口右下角坐标: "+str(window.bottomright) # 右下角坐标
    append_to_file(os.path.join(log_dir, '.txt'),log_str+"\n")
    print(log_str)

    return window.topleft,window.size

def check_window_position(window_name):

    #更新窗口位置
    while True:
        window = pgw.getWindowsWithTitle(window_name)[0]  # 以标题部分匹配，如'Endfield'

        if window.topleft != task_manager.window_position:
            task_manager.window_position = window.topleft
        if window.size != task_manager.window_size:
            task_manager.window_size = window.size

        time.sleep(0.1)

def debug_mission(task_manager):
    # task_manager.routine()
    # task_manager.task_daily_check_in()
    # task_manager.task_daily_auto_battle()
    # task_manager.task_auto_claim_gift()
    # task_manager.task_auto_check_free_wonder_pick()
    # task_manager.routine_versus()
    # task_manager.task_daily_check_in_versus()
    task_manager.task_auto_claim_gift_versus()
    # task_manager.task_auto_check_free_wonder_pick_versus()


if __name__ == "__main__":

    window_name = "Endfield"

    #region ---启动程序，初始化---

    #region ---路径---
    # 获取当前目录路径
    if getattr(sys, 'frozen', False):  # 检查是否为打包后的可执行文件
        # --- 打包后的 exe 环境 ---
        
        # 获取资源路径 (图片、UI文件等在 _MEIPASS 临时目录下)
        # 使用 getattr 安全获取，防止代码在未打包时直接运行报错
        bundle_dir = getattr(sys, '_MEIPASS', os.path.abspath(os.path.dirname(__file__))) 
        
        # 获取 exe 实际存放的路径 (用于存放日志、配置文件)
        current_path = os.path.dirname(sys.executable) # exe文件实际所在位置
        
        current_name = os.path.basename(sys.executable)
        
    else:
        current_path = os.getcwd() #当前工作目录，JupyterNotebook环境
        current_path = os.path.dirname(__file__) # 脚本运行环境目录，JupyterNotebook环境不能用
        
        current_name = os.path.basename(__file__)
    
    # 确保pic文件夹存在
    pic_dir = os.path.join(current_path, 'pic')
    if not os.path.exists(pic_dir):
        os.makedirs(pic_dir)
    # 确保log文件夹存在
    log_dir = os.path.join(pic_dir,'log')
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    #endregion

    #region ---程序开始日志---
    log_str = current_name + str(time.strftime("%Y-%m-%d %H:%M:%S",time.localtime()))
    append_to_file(os.path.join(log_dir, '.txt'),"\n"+log_str+"\n") # 添加log
    print(log_str)
    #endregion

    window_position, window_size = get_window_position(log_dir, window_name)
    
    program_start_time = datetime.now()
  
    task_manager = TaskManager(program_start_time, current_path, pic_dir, log_dir, window_position, window_size) # 代码实现了参数从全局范围传递到 class TaskManager 的过程

    #endregion ---初始化结束--- 

    #region ---线程区域---
    # 启动主循环线程
    main_thread = threading.Thread(target=task_manager.routine, name="MainLoopThread")
    main_thread.daemon = True
    main_thread.start()
    

    # 启动调度器线程
    # scheduler_thread = threading.Thread(target=scheduler, args=(task_manager,), name="SchedulerThread")
    # scheduler_thread.daemon = True
    # scheduler_thread.start()


    # 启动debug单任务线程
    # scheduler_thread = threading.Thread(target=debug_mission, args=(task_manager,), name="DebugMissionThread")
    # scheduler_thread.daemon = True
    # scheduler_thread.start()

    # 启动位置检测器线程
    check_window_position_thread = threading.Thread(target=check_window_position, args=(window_name,), name="CheckWindowPositionThread")
    check_window_position_thread.daemon = True
    check_window_position_thread.start()

    # 启动游戏状态检测器线程
    # status_checker_thread = threading.Thread(target=status_checker, args=(task_manager,), name="StatusCheckerThread")
    # status_checker_thread.daemon = True
    # status_checker_thread.start()
    
    #endregion
    

    # 保持主程序运行
    loop_indicator = 1
    while True:

        # TODO 增加判断是否需要重启整个程序
        if np.mod(loop_indicator,10) == 0: #TODO
            # 每分钟判断一次
            loop_indicator = 1 # 重置计数器
            
            # if 需要重启:
                # 重启
            # subprocess.Popen([sys.executable, __file__])
            # sys.exit()

        loop_indicator += 1
        time.sleep(1)
