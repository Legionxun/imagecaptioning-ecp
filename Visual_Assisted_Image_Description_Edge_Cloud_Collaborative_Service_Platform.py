# Visual_Assisted_Image_Description_Edge_Cloud_Collaborative_Service_Platform.py
# -*- coding: utf-8 -*-
import os, threading, concurrent.futures, configparser, logging, ctypes
import platform, datetime, glob, time, dashscope, sys, certifi
from pathlib import Path
from dashscope import MultiModalConversation
from dashscope.audio.tts import SpeechSynthesizer
from openai import OpenAI
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.image import Image
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.filechooser import FileChooserIconView
from kivy.uix.widget import Widget
from kivy.uix.dropdown import DropDown
from kivy.core.window import Window
from kivy.clock import Clock
from kivy.core.text import LabelBase
from kivy.graphics import Color, Rectangle


def get_base_path():
    """获取基础路径"""
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    else:
        return os.path.dirname(os.path.abspath(__file__))

def where():
    """替代certifi的where函数"""
    base_path = get_base_path()
    cert_path = os.path.join(base_path, 'certifi', 'cacert.pem')

    # 检查是否存在cacert.pem文件
    if not os.path.exists(cert_path):
        cert_path = os.path.join(os.path.dirname(sys.executable), 'certifi', 'cacert.pem')
    if os.path.exists(cert_path):
        return cert_path
    try:
        import certifi as orig_certifi
        return orig_certifi.where()
    except ImportError:
        return os.path.join(os.path.dirname(__file__), 'cacert.pem')

def contents():
    """替代certifi的contents函数"""
    cert_path = where()
    try:
        with open(cert_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        logging.error(f"读取证书文件失败: {str(e)}")
        return ""

class ImageProcessorCore:
    """图像处理器核心类"""
    def __init__(self, api_key="", folder_path=r"\\192.168.43.39\sambashare\JPEGImages",
                 audio_output_path=r"\\192.168.43.39\sambashare\feedback_voice"):
        self.api_key = api_key
        self.folder_path = folder_path
        self.audio_output_path = audio_output_path
        self.processed_files = set()
        self.monitoring = False
        self.log_callback = None
        self.log_messages = []
        self.interrupt_event = threading.Event()
        self.monitor_thread = None

        # 尝试从环境变量或配置文件加载API密钥
        if api_key:
            dashscope.api_key = api_key

    def set_api_key(self, api_key):
        """设置API密钥"""
        self.api_key = api_key
        dashscope.api_key = api_key

    def set_paths(self, folder_path, audio_output_path):
        """设置路径参数"""
        self.folder_path = folder_path
        self.audio_output_path = audio_output_path

    def set_log_callback(self, callback):
        """设置日志回调函数"""
        self.log_callback = callback

    def log_message(self, message):
        """记录日志消息"""
        timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_entry = f"[{timestamp}] {message}"
        self.log_messages.append(log_entry)

        if self.log_callback:
            self.log_callback(message)
        else:
            print(message)

    def save_logs_to_file(self):
        """保存日志到文件"""
        try:
            log_dir = "./logs"
            os.makedirs(log_dir, exist_ok=True)

            log_filename = f"{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
            log_filepath = os.path.join(log_dir, log_filename)
            with open(log_filepath, 'w', encoding='utf-8') as f:
                for log_entry in self.log_messages:
                    f.write(log_entry + '\n')

            if self.log_callback:
                self.log_callback(f"日志已保存到: {log_filepath}")

        except Exception as e:
            if self.log_callback:
                self.log_callback(f"保存日志文件失败: {str(e)}")

    def setup_api_key(self):
        """设置API密钥，从环境变量或配置文件加载"""
        api_key = os.getenv("DASHSCOPE_API_KEY")
        if not api_key:
            config_path = Path.home() / '.dashscope/config'
            if config_path.exists():
                try:
                    config = configparser.ConfigParser()
                    config.read(config_path)
                    api_key = config.get('DEFAULT', 'api_key', fallback=None)
                    self.log_message("从配置文件加载API密钥")
                except Exception as e:
                    self.log_message(f"读取配置文件失败: {str(e)}")

        if api_key:
            self.api_key = api_key
            dashscope.api_key = api_key
            self.log_message("API密钥设置完成")

        return api_key

    def enhance_description(self, description):
        """使用deepseek-v3.1对描述进行优化"""
        try:
            client = OpenAI(
                api_key=dashscope.api_key,
                base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
            )
            messages = [
                {
                    "role": "system",
                    "content": "你是一个专业的视觉描述助手，需要为盲人用户优化图像描述。描述应控制在200字以内，使用简洁明确的语言。"
                },
                {
                    "role": "user",
                    "content": f"请优化以下图像描述，使其更适合盲人理解：{description}。"
                               "重点描述物体的形状、材质、大小比例、空间位置关系、可能的声音或触感，突出周围可能存在的文字。"
                               "避免使用视觉术语，以'在你的面前是'开头，并在最后添加'你可以听到/感受到'的感官描述，无需强调字数。"
                }
            ]

            def call_llm_api():
                return client.chat.completions.create(
                    model="deepseek-v3.1",
                    messages=messages,
                    extra_body={"enable_thinking": True},
                    stream=True,
                    stream_options={
                        "include_usage": True
                    },
                )

            with concurrent.futures.ThreadPoolExecutor() as executor:
                future = executor.submit(call_llm_api)
                try:
                    while not future.done():
                        if not self.monitoring:
                            self.log_message("描述优化已中断")
                            return description, "操作已中断"
                        time.sleep(0.1)
                    completion = future.result()
                except Exception as e:
                    if not self.monitoring:
                        self.log_message("描述优化已中断")
                        return description, "操作已中断"
                    self.log_message(f"调用LLM失败: {str(e)}")
                    return description, ""

            reasoning_content, answer_content = "", ""

            for chunk in completion:
                if not self.monitoring:
                    self.log_message("描述优化已中断")
                    return description, "操作已中断"

                if not chunk.choices:
                    continue

                delta = chunk.choices[0].delta
                if hasattr(delta, "reasoning_content") and delta.reasoning_content is not None:
                    reasoning_content += delta.reasoning_content

                if hasattr(delta, "content") and delta.content:
                    answer_content += delta.content

            return answer_content, reasoning_content
        except Exception as e:
            if not self.monitoring:
                self.log_message("描述优化已中断")
                return description, "操作已中断"
            self.log_message(f"优化描述时出错: {str(e)}")
            return description, ""

    def analyze_image(self, image_path):
        """分析图像并进行文本转语音处理"""
        try:
            self.log_message(f"开始处理图像: {image_path}")

            messages = [
                {
                    "role": "system",
                    "content": [{"text": "你是一个专业的视觉描述助手，需要为盲人用户描述图像内容。"
                                         "请专注于触觉、听觉和空间关系描述，避免使用视觉术语。"
                                         "描述应控制在200字以内，使用简洁明确的语言。"}]
                },
                {
                    "role": "user",
                    "content": [
                        {"image": image_path},
                        {"text": "请用适合盲人理解的方式描述这个场景。"
                                 "重点描述物体的形状、材质、大小比例、空间位置关系以及可能的声音或触感，突出周围可能存在的文字。"
                                 "请以'在你的面前是'开头，并在最后添加'你可以听到/感受到'的感官描述。"}
                    ]
                }
            ]

            def call_multimodal_api():
                return MultiModalConversation.call(
                    api_key=dashscope.api_key,
                    model='qwen-vl-max',
                    messages=messages,
                    max_tokens=200
                )

            with concurrent.futures.ThreadPoolExecutor() as executor:
                future = executor.submit(call_multimodal_api)
                try:
                    while not future.done():
                        if not self.monitoring:
                            self.log_message("图像分析已中断")
                            return False
                        time.sleep(0.1)
                    response = future.result()
                except Exception as e:
                    if not self.monitoring:
                        self.log_message("图像分析已中断")
                        return False
                    self.log_message(f"图像理解失败: {str(e)}")
                    return False

            # 检查响应是否有效
            if response.status_code != 200:
                self.log_message(f"图像理解失败，状态码: {response.status_code}")
                self.log_message(f"错误信息: {response.message}")
                return False

            # 检查是否需要停止
            if not self.monitoring:
                self.log_message("图像分析已中断")
                return False

            # 提取描述文本
            description = response.output.choices[0].message.content[0]['text']
            self.log_message("原始描述结果: " + description + "\n")

            # 优化描述文本
            enhanced_description, reasoning = self.enhance_description(description)

            if not self.monitoring:
                self.log_message("图像处理已中断")
                return False

            self.log_message("思考过程: " + reasoning + "\n")
            self.log_message("优化后的描述: " + enhanced_description + "\n")

            # 文本转语音
            def call_tts_api():
                return SpeechSynthesizer.call(
                    model='sambert-zhichu-v1',
                    text=enhanced_description,
                    sample_rate=48000,
                    format='wav',
                    voice='zhiyan'
                )

            with concurrent.futures.ThreadPoolExecutor() as executor:
                future = executor.submit(call_tts_api)
                try:
                    while not future.done():
                        if not self.monitoring:
                            self.log_message("语音合成已中断")
                            return False
                        time.sleep(0.1)
                    result = future.result()
                except Exception as e:
                    if not self.monitoring:
                        self.log_message("语音合成已中断")
                        return False
                    self.log_message(f"语音合成失败: {str(e)}")
                    return False

            if not self.monitoring:
                self.log_message("语音合成已中断")
                return False

            # 检查语音合成结果
            if result.get_audio_data() is not None:
                audio_filename = f"recognize_result.wav"
                audio_path = os.path.join(self.audio_output_path, audio_filename)

                with open(audio_path, 'wb') as f:
                    f.write(result.get_audio_data())

                self.log_message(f"语音文件已保存至: {audio_path}")
                return True
            else:
                self.log_message("语音合成失败: " + str(result))
                return False
        except Exception as e:
            if not self.monitoring:
                self.log_message("图像处理已中断")
                return False
            self.log_message(f"处理图像时出错: {str(e)}")
            return False

    def process_new_files(self):
        """处理新文件"""
        try:
            # 获取当前文件夹中的所有文件（按修改时间排序）
            files = glob.glob(os.path.join(self.folder_path, '*'))
            files.sort(key=os.path.getmtime)

            new_files = [f for f in files if f not in self.processed_files]
            processed_count = 0

            # 处理新文件
            for new_file in new_files:
                if not self.monitoring:
                    self.log_message("文件处理已中断")
                    return processed_count

                self.log_message("\n" + "=" * 50)
                self.log_message(f"检测到新文件: {new_file}")

                if self.analyze_image(new_file):
                    self.processed_files.add(new_file)
                    self.log_message(f"文件处理完成: {new_file}")
                    processed_count += 1
                else:
                    if not self.monitoring:
                        self.log_message("文件处理已中断")
                        return processed_count
                    self.log_message(f"文件处理失败: {new_file}")

            return processed_count
        except Exception as e:
            if not self.monitoring:
                self.log_message("文件处理已中断")
                return 0
            self.log_message(f"处理新文件时出错: {str(e)}")
            return 0

    def start_monitoring(self, callback=None):
        """开始监控文件夹"""
        if callback:
            self.set_log_callback(callback)

        self.monitoring = True
        self.interrupt_event.clear()
        self.log_message("开始监控图像文件夹...")

        if callback:
            callback("开始监控图像文件夹...")

        def monitoring_loop():
            while self.monitoring:
                try:
                    processed_count = self.process_new_files()

                    if callback:
                        if processed_count > 0:
                            callback(f"处理了 {processed_count} 个新文件")
                        else:
                            callback("等待新文件...")

                    if self.interrupt_event.wait(5):
                        if callback:
                            callback("监控已停止")
                        return

                except Exception as e:
                    error_msg = f"主循环发生错误: {str(e)}"
                    self.log_message(error_msg)
                    if callback:
                        callback(error_msg)
                    if self.interrupt_event.wait(10):
                        if callback:
                            callback("监控已停止")
                        return

        self.monitor_thread = threading.Thread(target=monitoring_loop, daemon=True)
        self.monitor_thread.start()

    def stop_monitoring(self):
        """停止监控"""
        self.monitoring = False
        self.interrupt_event.set()
        self.log_message("监控已停止")
        self.save_logs_to_file()


class ImageProcessorApp(App):
    """图形界面应用程序类"""
    def build(self):
        """创建图形界面"""
        self.title = "视觉辅助图像描述边云协同服务平台"

        Window.clearcolor = (1, 1, 1, 1)
        Window.size = (1000, 800)

        user32 = ctypes.windll.user32
        screen_width = user32.GetSystemMetrics(0)
        screen_height = user32.GetSystemMetrics(1)
        Window.left = (screen_width - Window.width) / 4
        Window.top = (screen_height - Window.height) / 4

        # 设置应用程序图标
        icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "img", "icon.ico")
        if os.path.exists(icon_path):
            Window.set_icon(icon_path)

        log_dir = "./logs"
        os.makedirs(log_dir, exist_ok=True)

        self.main_layout = BoxLayout(orientation='vertical', padding=15, spacing=15)
        self.create_ui()

        # 初始化处理器
        self.processor = ImageProcessorCore()
        self.processor.set_log_callback(self.add_log_message)
        self.load_api_key()
        self.monitor_thread = None

        return self.main_layout

    def create_ui(self):
        """创建主界面"""
        # 创建菜单栏
        menu_bar = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=50,
            spacing=5,
            padding=[10, 0, 10, 0]
        )
        with menu_bar.canvas.before:
            Color(1, 1, 1, 1)
            self.menu_rect = Rectangle(pos=menu_bar.pos, size=menu_bar.size)
        menu_bar.bind(pos=self.update_menu_rect, size=self.update_menu_rect)

        # 文件菜单
        file_menu_btn = Button(
            text='文件',
            size_hint_x=None,
            width=80,
            font_name='zh',
            background_color=(1, 1, 1, 1),
            color=(1, 1, 1, 1),
            bold=True
        )
        file_menu = DropDown()
        file_menu_btn.bind(on_release=file_menu.open)

        exit_btn = Button(
            text='退出',
            size_hint_y=None,
            height=44,
            font_name='zh',
            background_color=(1, 1, 1, 1),
            color=(1, 1, 1, 1)
        )
        exit_btn.bind(on_press=self.exit_app)
        file_menu.add_widget(exit_btn)

        # 帮助菜单
        help_menu_btn = Button(
            text='帮助',
            size_hint_x=None,
            width=80,
            font_name='zh',
            background_color=(1, 1, 1, 1),
            color=(1, 1, 1, 1),
            bold=True
        )
        help_menu = DropDown()
        help_menu_btn.bind(on_release=help_menu.open)

        about_btn = Button(
            text='关于',
            size_hint_y=None,
            height=44,
            font_name='zh',
            background_color=(1, 1, 1, 1),
            color=(1, 1, 1, 1)
        )
        about_btn.bind(on_press=self.show_about)
        help_menu.add_widget(about_btn)

        menu_bar.add_widget(file_menu_btn)
        menu_bar.add_widget(help_menu_btn)
        menu_bar.add_widget(Widget())

        self.main_layout.add_widget(menu_bar)

        # 添加菜单按钮的悬停效果
        file_menu_btn.original_color = (1, 1, 1, 1)
        file_menu_btn.hover_color = (1, 1, 1, 1)
        file_menu_btn.bind(on_enter=self.on_button_enter)
        file_menu_btn.bind(on_leave=self.on_button_leave)

        help_menu_btn.original_color = (1, 1, 1, 1)
        help_menu_btn.hover_color = (1, 1, 1, 1)
        help_menu_btn.bind(on_enter=self.on_button_enter)
        help_menu_btn.bind(on_leave=self.on_button_leave)

        # 标题区域
        title_layout = BoxLayout(size_hint_y=None, height=60)
        with title_layout.canvas.before:
            Color(0.1, 0.5, 0.7, 1)  # 更深的蓝色背景
            self.title_rect = Rectangle(pos=title_layout.pos, size=title_layout.size)
        title_layout.bind(pos=self.update_title_rect, size=self.update_title_rect)

        title_label = Label(
            text="视觉辅助图像描述边云协同服务平台",
            font_name='zh',
            font_size=24,
            bold=True,
            color=(1, 1, 1, 1)  # 白色文字
        )
        title_layout.add_widget(title_label)
        self.main_layout.add_widget(title_layout)

        # API密钥区域
        api_box = BoxLayout(orientation='vertical', size_hint_y=None, height=90, spacing=5)
        with api_box.canvas.before:
            Color(0.93, 0.95, 0.98, 1)  # 淡蓝灰色背景
            self.api_rect = Rectangle(pos=api_box.pos, size=api_box.size)
        api_box.bind(pos=self.update_api_rect, size=self.update_api_rect)

        api_header = Label(
            text="阿里云API配置",
            font_name='zh',
            size_hint_y=None,
            height=50,
            halign='left',
            color=(0.1, 0.3, 0.6, 1),  # 深蓝色
            bold=True
        )
        api_header.bind(size=api_header.setter('text_size'))

        api_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=50)
        api_label = Label(text="API密钥:", size_hint_x=None, width=150, font_name='zh', color=(0.1, 0.1, 0.1, 1))
        self.api_input = TextInput(password=True, multiline=False, font_name='zh')
        api_layout.add_widget(api_label)
        api_layout.add_widget(self.api_input)

        api_box.add_widget(api_header)
        api_box.add_widget(api_layout)
        self.main_layout.add_widget(api_box)

        # 路径配置区域
        path_box = BoxLayout(orientation='vertical', size_hint_y=None, height=150, spacing=5)
        with path_box.canvas.before:
            Color(0.96, 0.97, 0.94, 1)  # 淡绿灰色背景
            self.path_rect = Rectangle(pos=path_box.pos, size=path_box.size)
        path_box.bind(pos=self.update_path_rect, size=self.update_path_rect)

        path_header = Label(
            text="数据路径配置",
            font_name='zh',
            size_hint_y=None,
            height=50,
            halign='left',
            color=(0.1, 0.5, 0.3, 1),  # 深绿色
            bold=True
        )
        path_header.bind(size=path_header.setter('text_size'))

        # 图像文件夹路径区域
        image_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=50)
        image_label = Label(text="图像文件夹:", size_hint_x=None, width=150, font_name='zh', color=(0.1, 0.1, 0.1, 1))
        self.image_input = TextInput(text=r"\\192.168.43.39\sambashare\JPEGImages", multiline=False, font_name='zh')
        image_button = Button(
            text="浏览",
            size_hint_x=None,
            width=80,
            font_name='zh',
            background_color=(0.3, 0.6, 0.9, 1)  # 蓝色按钮
        )
        image_button.bind(on_press=self.select_image_folder)
        # 添加悬停效果
        image_button.original_color = (0.3, 0.6, 0.9, 1)
        image_button.hover_color = (0.5, 0.8, 1.0, 1)
        image_button.pressed_color = (0.2, 0.5, 0.8, 1)
        image_button.bind(on_enter=self.on_button_enter)
        image_button.bind(on_leave=self.on_button_leave)
        image_layout.add_widget(image_label)
        image_layout.add_widget(self.image_input)
        image_layout.add_widget(image_button)

        # 音频输出路径区域
        audio_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=50)
        audio_label = Label(text="音频输出:", size_hint_x=None, width=150, font_name='zh', color=(0.1, 0.1, 0.1, 1))
        self.audio_input = TextInput(text=r"\\192.168.43.39\sambashare\feedback_voice", multiline=False, font_name='zh')
        audio_button = Button(
            text="浏览",
            size_hint_x=None,
            width=80,
            font_name='zh',
            background_color=(0.3, 0.6, 0.9, 1)  # 蓝色按钮
        )
        audio_button.bind(on_press=self.select_audio_folder)
        # 添加悬停效果
        audio_button.original_color = (0.3, 0.6, 0.9, 1)
        audio_button.hover_color = (0.5, 0.8, 1.0, 1)
        audio_button.pressed_color = (0.2, 0.5, 0.8, 1)
        audio_button.bind(on_enter=self.on_button_enter)
        audio_button.bind(on_leave=self.on_button_leave)
        audio_layout.add_widget(audio_label)
        audio_layout.add_widget(self.audio_input)
        audio_layout.add_widget(audio_button)

        path_box.add_widget(path_header)
        path_box.add_widget(image_layout)
        path_box.add_widget(audio_layout)
        self.main_layout.add_widget(path_box)

        # 控制按钮区域
        button_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=60, spacing=20)
        self.start_button = Button(
            text="开始监控",
            font_name='zh',
            background_color=(0.1, 0.6, 0.3, 1),  # 深绿色
            font_size=16,
            bold=True
        )
        self.start_button.bind(on_press=self.start_monitoring)
        # 添加悬停效果
        self.start_button.original_color = (0.1, 0.6, 0.3, 1)
        self.start_button.hover_color = (0.3, 0.8, 0.5, 1)
        self.start_button.pressed_color = (0.05, 0.5, 0.2, 1)
        self.start_button.bind(on_enter=self.on_button_enter)
        self.start_button.bind(on_leave=self.on_button_leave)

        self.stop_button = Button(
            text="停止监控",
            font_name='zh',
            background_color=(0.8, 0.2, 0.2, 1),  # 深红色
            font_size=16,
            bold=True,
            disabled=True
        )
        self.stop_button.bind(on_press=self.stop_monitoring)
        # 添加悬停效果
        self.stop_button.original_color = (0.8, 0.2, 0.2, 1)
        self.stop_button.hover_color = (0.9, 0.4, 0.4, 1)
        self.stop_button.pressed_color = (0.7, 0.1, 0.1, 1)
        self.stop_button.bind(on_enter=self.on_button_enter)
        self.stop_button.bind(on_leave=self.on_button_leave)

        button_layout.add_widget(self.start_button)
        button_layout.add_widget(self.stop_button)
        self.main_layout.add_widget(button_layout)

        # 日志显示区域
        log_box = BoxLayout(orientation='vertical', spacing=5)
        log_header = Label(
            text="运行日志",
            font_name='zh',
            size_hint_y=None,
            height=50,
            halign='left',
            color=(0.7, 0.4, 0.1, 1),  # 棕色
            bold=True
        )
        log_header.bind(size=log_header.setter('text_size'))

        self.log_layout = GridLayout(cols=1, spacing=5, size_hint_y=None)
        self.log_layout.bind(minimum_height=self.log_layout.setter('height'))

        scroll_view = ScrollView()
        with scroll_view.canvas.before:
            Color(0.98, 0.98, 0.98, 1)  # 浅灰色背景
            self.scroll_rect = Rectangle(pos=scroll_view.pos, size=scroll_view.size)
        scroll_view.bind(pos=self.update_scroll_rect, size=self.update_scroll_rect)
        scroll_view.add_widget(self.log_layout)
        log_box.add_widget(log_header)
        log_box.add_widget(scroll_view)
        self.main_layout.add_widget(log_box)

    def update_title_rect(self, instance, value):
        """更新标题区域背景"""
        self.title_rect.pos = instance.pos
        self.title_rect.size = instance.size

    def update_api_rect(self, instance, value):
        """更新API配置区域背景"""
        self.api_rect.pos = instance.pos
        self.api_rect.size = instance.size

    def update_path_rect(self, instance, value):
        """更新路径配置区域背景"""
        self.path_rect.pos = instance.pos
        self.path_rect.size = instance.size

    def update_scroll_rect(self, instance, value):
        """更新日志滚动区域背景"""
        self.scroll_rect.pos = instance.pos
        self.scroll_rect.size = instance.size

    def update_menu_rect(self, instance, value):
        """更新菜单栏背景"""
        self.menu_rect.pos = instance.pos
        self.menu_rect.size = instance.size

    def on_button_enter(self, instance):
        """按钮悬停事件"""
        if not instance.disabled and hasattr(instance, 'original_color') and hasattr(instance, 'hover_color'):
            instance.background_color = instance.hover_color

    def on_button_leave(self, instance):
        """按钮离开事件"""
        if not instance.disabled and hasattr(instance, 'original_color'):
            instance.background_color = instance.original_color

    def load_api_key(self):
        """加载API密钥"""
        api_key = os.getenv("DASHSCOPE_API_KEY")

        if not api_key:
            config_path = Path.home() / '.dashscope/config'
            if config_path.exists():
                try:
                    config = configparser.ConfigParser()
                    config.read(config_path, encoding='utf-8')
                    api_key = config.get('DEFAULT', 'api_key', fallback=None)
                except Exception as e:
                    pass

        # 设置输入框
        if api_key:
            self.api_input.text = api_key

    def select_image_folder(self, instance):
        """选择图像文件夹"""
        content = BoxLayout(orientation='vertical', spacing=10)
        filechooser = FileChooserIconView(path='.', dirselect=True)
        filechooser.filters = [lambda folder, filename: os.path.isdir(os.path.join(folder, filename))]
        content.add_widget(filechooser)
        button_layout = BoxLayout(size_hint_y=None, height=50, spacing=10)
        select_button = Button(
            text="选择",
            font_name='zh',
            background_color=(0.1, 0.6, 0.3, 1)  # 深绿色
        )
        # 添加悬停效果
        select_button.original_color = (0.1, 0.6, 0.3, 1)
        select_button.hover_color = (0.3, 0.8, 0.5, 1)
        select_button.pressed_color = (0.05, 0.5, 0.2, 1)
        select_button.bind(on_enter=self.on_button_enter)
        select_button.bind(on_leave=self.on_button_leave)

        cancel_button = Button(
            text="取消",
            font_name='zh',
            background_color=(0.6, 0.6, 0.6, 1)  # 灰色
        )
        # 添加悬停效果
        cancel_button.original_color = (0.6, 0.6, 0.6, 1)
        cancel_button.hover_color = (0.8, 0.8, 0.8, 1)
        cancel_button.pressed_color = (0.5, 0.5, 0.5, 1)
        cancel_button.bind(on_enter=self.on_button_enter)
        cancel_button.bind(on_leave=self.on_button_leave)

        button_layout.add_widget(select_button)
        button_layout.add_widget(cancel_button)
        content.add_widget(button_layout)
        popup = Popup(
            title="选择图像文件夹",
            content=content,
            size_hint=(0.9, 0.9),
            title_font='zh'
        )

        def select_path(instance):
            if filechooser.selection:
                self.image_input.text = filechooser.selection[0]
            popup.dismiss()

        def cancel_path(instance):
            popup.dismiss()

        select_button.bind(on_press=select_path)
        cancel_button.bind(on_press=cancel_path)

        popup.open()

    def select_audio_folder(self, instance):
        """选择音频文件夹"""
        content = BoxLayout(orientation='vertical', spacing=10)
        filechooser = FileChooserIconView(path='.', dirselect=True)
        filechooser.filters = [lambda folder, filename: os.path.isdir(os.path.join(folder, filename))]
        content.add_widget(filechooser)
        button_layout = BoxLayout(size_hint_y=None, height=50, spacing=10)
        select_button = Button(
            text="选择",
            font_name='zh',
            background_color=(0.1, 0.6, 0.3, 1)
        )
        # 添加悬停效果
        select_button.original_color = (0.1, 0.6, 0.3, 1)
        select_button.hover_color = (0.3, 0.8, 0.5, 1)
        select_button.pressed_color = (0.05, 0.5, 0.2, 1)
        select_button.bind(on_enter=self.on_button_enter)
        select_button.bind(on_leave=self.on_button_leave)

        cancel_button = Button(
            text="取消",
            font_name='zh',
            background_color=(0.6, 0.6, 0.6, 1)
        )
        # 添加悬停效果
        cancel_button.original_color = (0.6, 0.6, 0.6, 1)
        cancel_button.hover_color = (0.8, 0.8, 0.8, 1)
        cancel_button.pressed_color = (0.5, 0.5, 0.5, 1)
        cancel_button.bind(on_enter=self.on_button_enter)
        cancel_button.bind(on_leave=self.on_button_leave)

        button_layout.add_widget(select_button)
        button_layout.add_widget(cancel_button)
        content.add_widget(button_layout)
        popup = Popup(
            title="选择音频输出文件夹",
            content=content,
            size_hint=(0.9, 0.9),
            title_font='zh'
        )

        def select_path(instance):
            if filechooser.selection:
                self.audio_input.text = filechooser.selection[0]
            popup.dismiss()

        def cancel_path(instance):
            popup.dismiss()

        select_button.bind(on_press=select_path)
        cancel_button.bind(on_press=cancel_path)

        popup.open()

    def start_monitoring(self, instance):
        """开始监控图像文件夹"""
        api_key = self.api_input.text.strip()
        image_folder = self.image_input.text.strip()
        audio_output = self.audio_input.text.strip()

        if not api_key:
            self.show_message("警告", "请输入DashScope API密钥")
            return

        if not image_folder:
            self.show_message("警告", "请输入图像文件夹路径")
            return

        if not audio_output:
            self.show_message("警告", "请输入音频输出路径")
            return

        if not os.path.exists(image_folder):
            self.show_message("警告", "图像文件夹路径不存在")
            return

        # 创建音频输出目录
        os.makedirs(audio_output, exist_ok=True)

        # 设置API密钥和路径
        self.processor.set_api_key(api_key)
        self.processor.set_paths(image_folder, audio_output)

        try:
            config_path = Path.home() / '.dashscope/config'
            config_path.parent.mkdir(parents=True, exist_ok=True)
            config = configparser.ConfigParser()
            config['DEFAULT'] = {'api_key': api_key}

            with open(config_path, 'w', encoding='utf-8') as configfile:
                config.write(configfile)
        except Exception as e:
            self.add_log_message(f"保存配置文件失败: {str(e)}")

        self.start_button.disabled = True
        self.stop_button.disabled = False
        def start_monitoring_thread():
            self.processor.start_monitoring(self.add_log_message)

        threading.Thread(target=start_monitoring_thread, daemon=True).start()

    def stop_monitoring(self, instance):
        """停止监控"""
        def stop_monitoring_thread():
            self.processor.stop_monitoring()
            if self.processor.monitor_thread and self.processor.monitor_thread.is_alive():
                start_time = time.time()
                while self.processor.monitor_thread.is_alive() and (time.time() - start_time) < 5:
                    time.sleep(0.1)
            Clock.schedule_once(lambda dt: setattr(self.start_button, 'disabled', False))
            Clock.schedule_once(lambda dt: setattr(self.stop_button, 'disabled', True))

        threading.Thread(target=stop_monitoring_thread, daemon=True).start()
        self.add_log_message("正在停止监控...")

    def add_log_message(self, message):
        Clock.schedule_once(lambda dt: self._add_log_message_sync(message), 0)

    def _add_log_message_sync(self, message):
        """在日志区域添加消息"""
        max_log_entries = 100
        if len(self.log_layout.children) >= max_log_entries:
            self.log_layout.remove_widget(self.log_layout.children[-1])

        label = Label(
            text=message,
            size_hint_y=None,
            height=30,
            text_size=(750, None),
            font_name='zh',
            halign='left',
            valign='middle',
            color=(0.1, 0.1, 0.1, 1)
        )
        label.bind(texture_size=label.setter('size'))
        self.log_layout.add_widget(label)
        self.log_layout.parent.scroll_y = 0

    def show_message(self, title, message):
        """显示弹窗消息"""
        popup = Popup(
            title=title,
            content=Label(text=message, font_name='zh'),
            size_hint=(None, None),
            size=(800, 600)
        )
        popup.open()

    def show_about(self, instance):
        """显示关于对话框"""
        about_content = BoxLayout(orientation='vertical', padding=15, spacing=15)

        with about_content.canvas.before:
            Color(0.95, 0.96, 0.98, 1)
            self.about_bg = Rectangle(pos=about_content.pos, size=about_content.size)
        about_content.bind(pos=self._update_about_bg, size=self._update_about_bg)

        # 标题
        title_label = Label(
            text="视觉辅助图像描述边云协同服务平台",
            font_name='zh',
            font_size=28,
            bold=True,
            color=(0.1, 0.5, 0.7, 1),
            size_hint_y=None,
            height=60
        )

        # 版本信息
        version_label = Label(
            text="版本: V1.0",
            font_name='zh',
            font_size=16,
            color=(0.3, 0.3, 0.3, 1),
            size_hint_y=None,
            height=30
        )

        # 描述文本
        about_text = '''
本软件旨在为视障人士提供图像识别和语音描述服务，通过阿里云DashScope的云AI模型对图像进行分析，并将结果转换为语音输出。

主要功能:
• 实时监控图像文件夹
• AI图像识别与描述
• 文本转语音输出
• 日志记录与管理

开发团队: 浙工大叮丁车队
开发时间: 2025年

© 2025 叮丁车队 版权所有
        '''.strip()

        about_label = Label(
            text=about_text,
            font_name='zh',
            halign='left',
            valign='top',
            text_size=(450, None),
            color=(0.1, 0.1, 0.1, 1)
        )
        about_label.bind(texture_size=about_label.setter('size'))

        scroll = ScrollView(size_hint_y=0.8)
        scroll.add_widget(about_label)

        # 按钮布局
        button_layout = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=50,
            spacing=10
        )

        icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "img", "icon.ico")
        if os.path.exists(icon_path):
            icon = Image(
                source=icon_path,
                size_hint_x=None,
                width=50
            )
            button_layout.add_widget(icon)

        button_layout.add_widget(Widget())

        close_btn = Button(
            text='关闭',
            size_hint_x=None,
            width=100,
            height=40,
            font_name='zh',
            background_color=(0.2, 0.6, 0.8, 1),
            color=(1, 1, 1, 1),
            bold=True
        )

        button_layout.add_widget(close_btn)
        button_layout.add_widget(Widget())

        about_content.add_widget(title_label)
        about_content.add_widget(version_label)
        about_content.add_widget(scroll)
        about_content.add_widget(button_layout)

        about_popup = Popup(
            title='',
            content=about_content,
            size_hint=(0.6, 0.7),
            separator_height=0,
            background='',
            title_font='zh'
        )

        close_btn.bind(on_press=about_popup.dismiss)
        about_popup.open()

    def _update_about_bg(self, instance, value):
        """更新关于窗口背景"""
        self.about_bg.pos = instance.pos
        self.about_bg.size = instance.size

    def exit_app(self, instance):
        """退出应用程序"""
        App.get_running_app().stop()

    def on_stop(self):
        """关闭应用程序时保存日志"""
        if self.processor.monitor_thread and self.processor.monitor_thread.is_alive():
            self.processor.stop_monitoring()
            start_time = time.time()
            while self.processor.monitor_thread.is_alive() and (time.time() - start_time) < 5:
                time.sleep(0.1)

        self.processor.save_logs_to_file()


# 主程序入口
if __name__ == '__main__':
    # 设置证书路径
    certifi.where = where
    certifi.contents = contents

    # 设置字体
    if platform.system() == "Windows":
        font_paths = [
            "C:/Windows/Fonts/msyh.ttc",  # 微软雅黑
            "C:/Windows/Fonts/simhei.ttf",  # 黑体
            "C:/Windows/Fonts/simsun.ttc"  # 宋体
        ]
        for font_path in font_paths:
            if os.path.exists(font_path):
                LabelBase.register(name='zh', fn_regular=font_path)
                break
        else:
            LabelBase.register(name='zh', fn_regular=None)
    else:
        LabelBase.register(name='zh', fn_regular=None)

    # 设置日志
    os.makedirs("./logs", exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler()
        ]
    )
    logger = logging.getLogger("ImageProcessor")

    # 运行应用程序
    ImageProcessorApp().run()
