# 视觉辅助图像描述边云协同服务平台

## Project Overview

This is an image recognition and voice description service software specifically designed for visually impaired individuals. By leveraging Alibaba Cloud's DashScope cloud AI models to analyze images and convert recognition results into voice output, it helps visually impaired users better understand their surrounding environment.

## Key Features

- **Real-time Monitoring**: Automatically monitors new image files in specified folders
- **Intelligent Recognition**: Uses Alibaba Cloud's Qwen-VL model for image content analysis
- **Description Optimization**: Employs DeepSeek model to optimize description text for better comprehension by blind users
- **Voice Synthesis**: Converts optimized descriptions into voice output
- **Log Recording**: Complete operation log recording and saving functionality
- **User-Friendly Interface**: Simple and intuitive graphical interface

## System Requirements

### Hardware Requirements

- Processor: 1GHz or faster
- Memory: 2GB RAM or more
- Storage: At least 100MB available space
- Network Connection: Stable internet connection

### Software Requirements

- Operating System: Windows 7/8/10/11
- Python 3.9.6 (Highly Recommended)

## Installation Steps

### Method 1: Using Pre-compiled Version (Recommended)

1. Download the latest version installation package from the release page
2. Run the installer and follow the prompts to complete installation
3. Launch the application

### Method 2: Running from Source Code

1. Ensure Python 3.9.6 is installed

2. Install dependency packages:

   ```bash
   pip install dashscope kivy openai certifi
   ```

3. Download the source code files

4. Run the main program:

   ```bash
   python Visual_Assisted_Image_Description_Edge_Cloud_Collaborative_Service_Platform.py
   ```

## Usage Instructions

### Initial Configuration

1. **Setting API Key**
   - Obtain Alibaba Cloud DashScope API key
   - Enter the key in the "Alibaba Cloud API Configuration" section

2. **Configuring Paths**
   - Image Folder: Set the directory to monitor for image files
   - Audio Output: Set the directory to save voice files

### Getting Started

1. Click the "Start Monitoring" button to initiate the service
2. The software will automatically monitor for new images in the specified folder
3. When new images are detected, automatic recognition and voice synthesis will occur
4. Voice files will be saved to the specified output directory

### Operation Guide

- **File Menu**: Provides exit program functionality
- **Help Menu**: View software information and version details
- **Operation Log**: Displays processing status and results in real-time

## Technical Architecture

### Core Components

1. **Image Processor Core** (`ImageProcessorCore`)
   - File monitoring and processing
   - AI model invocation and result processing
   - Voice synthesis management

2. **Graphical User Interface** (`ImageProcessorApp`)
   - Cross-platform interface based on Kivy framework
   - Real-time log display
   - User configuration management

### AI Service Integration

- **Image Recognition**: Alibaba Cloud Qwen-VL model
- **Text Optimization**: DeepSeek-V3.1 model
- **Voice Synthesis**: Alibaba Cloud Sambert voice synthesis

## Configuration Files

The software automatically creates configuration files in the user directory:
`~/.dashscope/config`

Contains API key and other setting information.

## Log Files

Log files are saved in the `logs` folder under the program directory, named with timestamps.

## Troubleshooting

### Common Issues

1. **API Key Errors**
   - Verify the key is correct
   - Confirm sufficient account balance

2. **Path Access Failures**
   - Check if folder paths exist
   - Confirm sufficient read/write permissions

3. **Network Connection Issues**
   - Check network connection status
   - Verify firewall settings

### Getting Help

If problems occur, please check the detailed error information in log files, or contact the technical support team.

## Version Information

- Current Version: V1.0
- Update Date: 2025
- Development Team: ZJUT Ding Ding Team

## License

© 2025 Ding Ding Team. All Rights Reserved.

## Disclaimer

This software is for learning and research purposes only. The developers are not responsible for any direct or indirect losses resulting from the use of this software.



## 项目简介

这是一个专为视障人士设计的图像识别和语音描述服务软件。通过阿里云DashScope的云AI模型对图像进行分析，并将识别结果转换为语音输出，帮助视障用户更好地理解周围环境。

## 主要功能

- **实时监控**: 自动监控指定文件夹中的新图像文件
- **智能识别**: 使用阿里云Qwen-VL模型进行图像内容分析
- **描述优化**: 通过DeepSeek模型优化描述文本，使其更适合盲人理解
- **语音合成**: 将优化后的描述转换为语音输出
- **日志记录**: 完整的操作日志记录和保存功能
- **用户友好界面**: 简洁直观的图形操作界面

## 系统要求

### 硬件要求

- 处理器: 1GHz或更快
- 内存: 2GB RAM或更多
- 存储空间: 至少100MB可用空间
- 网络连接: 稳定的互联网连接

### 软件要求

- 操作系统: Windows 7/8/10/11
- Python 3.9.6（强烈推荐）

## 安装步骤

### 方法一：使用预编译版本（推荐）

1. 从发布页面下载最新版本的安装包
2. 运行安装程序，按照提示完成安装
3. 启动应用程序

### 方法二：从源码运行

1. 确保已安装Python 3.9.6

2. 安装依赖包：

   ```bash
   pip install dashscope kivy openai certifi
   ```

3. 下载源码文件

4. 运行主程序：

   ```bash
   python Visual_Assisted_Image_Description_Edge_Cloud_Collaborative_Service_Platform.py
   ```

## 使用方法

### 首次配置

1. **设置API密钥**
   - 获取阿里云DashScope API密钥
   - 在"阿里云API配置"区域输入密钥

2. **配置路径**
   - 图像文件夹：设置监控的图像文件目录
   - 音频输出：设置语音文件的保存目录

### 开始使用

1. 点击"开始监控"按钮启动服务
2. 软件将自动监控指定文件夹中的新图像
3. 检测到新图像后会自动进行识别和语音合成
4. 语音文件将保存到指定的输出目录

### 操作说明

- **文件菜单**: 提供退出程序功能
- **帮助菜单**: 查看软件信息和版本信息
- **运行日志**: 实时显示处理状态和结果

## 技术架构

### 核心组件

1. **图像处理器核心** (`ImageProcessorCore`)
   - 文件监控和处理
   - AI模型调用和结果处理
   - 语音合成管理

2. **图形用户界面** (`ImageProcessorApp`)
   - 基于Kivy框架的跨平台界面
   - 实时日志显示
   - 用户配置管理

### AI服务集成

- **图像识别**: 阿里云Qwen-VL模型
- **文本优化**: DeepSeek-V3.1模型
- **语音合成**: 阿里云Sambert语音合成

## 配置文件

软件会自动在用户目录下创建配置文件：
`~/.dashscope/config`

包含API密钥等设置信息。

## 日志文件

日志文件保存在程序目录下的`logs`文件夹中，按时间戳命名。

## 故障排除

### 常见问题

1. **API密钥错误**
   - 检查密钥是否正确
   - 确认账户余额充足

2. **路径访问失败**
   - 检查文件夹路径是否存在
   - 确认有足够的读写权限

3. **网络连接问题**
   - 检查网络连接状态
   - 确认防火墙设置

### 获取帮助

如遇问题，请查看日志文件中的详细错误信息，或联系技术支持团队。

## 版本信息

- 当前版本: V1.0
- 更新日期: 2025年
- 开发团队: 浙工大叮丁车队

## 许可证

© 2025 叮丁车队 版权所有

## 免责声明

本软件仅供学习和研究使用，开发者不对因使用本软件而产生的任何直接或间接损失承担责任。
