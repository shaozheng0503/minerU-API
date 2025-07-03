# =============================================
# PDF解析API客户端程序
# 功能：调用远程API将PDF文件转换为JSON和Markdown格式
# 作者：AI助手
# 版本：1.0
# =============================================

import os           # 用于文件和目录操作
import json         # 用于JSON数据处理
import requests     # 用于HTTP请求
from loguru import logger  # 用于日志记录
from typing import Optional  # 用于类型注解


def pdf_parse_main(
    pdf_path: str,
    parse_method: str = 'auto',
    model_json_path: str = None,
    is_json_md_dump: bool = True,
    output_dir: str = None,
    # =============================================
    # 重要提示：请替换为你的实际服务地址（云端或本地）
    # 如果是本地服务，通常格式为：http://localhost:8000
    # 如果是云端服务，使用提供的完整URL地址
    # =============================================
    api_base_url: str = "https://d07031108-mineru070310-318-2zhtpekl-8000.550c.cloud"
):
    """
    通过远程API执行PDF文件转换到JSON、Markdown的完整流程
    
    功能说明：
    1. 验证输入文件的存在性
    2. 创建输出目录结构
    3. 调用远程API进行PDF解析
    4. 保存解析结果到本地文件
    
    Args:
        pdf_path (str): PDF文件的完整路径或相对路径
        parse_method (str): 解析方法，支持三种模式：
                           - 'auto': 自动选择最佳解析方式（推荐）
                           - 'ocr': 使用OCR光学字符识别（适用于扫描文档）
                           - 'txt': 直接提取文本内容（适用于纯文本PDF）
        model_json_path (str): 预训练模型数据文件路径（可选，通常不需要）
        is_json_md_dump (bool): 是否将解析结果保存为JSON和Markdown文件
        output_dir (str): 输出目录路径，如果为None则使用PDF文件同级目录
        api_base_url (str): API服务的基础URL地址（需要根据实际服务地址修改）
    
    Returns:
        dict: 包含解析结果的字典数据，如果处理失败则返回None
    
    Raises:
        FileNotFoundError: 当指定的PDF文件不存在时抛出
        requests.RequestException: 当API调用过程中发生网络错误时抛出
    """
    try:
        # =============================================
        # 第一步：输入验证和预处理
        # =============================================
        
        # 检查PDF文件是否存在，如果不存在则抛出异常
        if not os.path.exists(pdf_path):
            logger.error(f"错误：PDF文件不存在 -> {pdf_path}")
            raise FileNotFoundError(f"PDF文件不存在: {pdf_path}")
        
        # 从PDF文件路径中提取文件名（不包含扩展名）
        # 例如："/path/to/document.pdf" -> "document"
        pdf_name = os.path.basename(pdf_path).split(".")[0]
        
        # 确定输出目录路径
        if output_dir:
            # 如果用户指定了输出目录，在该目录下创建以PDF文件名命名的子目录
            output_path = os.path.join(output_dir, pdf_name)
        else:
            # 如果用户没有指定输出目录，在PDF文件所在目录创建同名子目录
            pdf_path_parent = os.path.dirname(pdf_path)
            output_path = os.path.join(pdf_path_parent, pdf_name)
        
        # =============================================
        # 第二步：创建输出目录结构
        # =============================================
        
        # 创建主输出目录，exist_ok=True表示如果目录已存在不会报错
        os.makedirs(output_path, exist_ok=True)
        
        # 创建图片输出目录，用于存储PDF中提取的图片
        output_image_path = os.path.join(output_path, 'images')
        os.makedirs(output_image_path, exist_ok=True)
        
        # 记录处理开始的信息
        logger.info(f"📄 开始处理PDF文件: {pdf_path}")
        logger.info(f"🔧 使用解析方法: {parse_method}")
        logger.info(f"📁 输出目录: {output_path}")
        
        # =============================================
        # 第三步：准备API请求
        # =============================================
        
        # 构建完整的API请求URL
        api_url = f"{api_base_url}/projects/pdf_parse_main"
        logger.info(f"🌐 API服务地址: {api_url}")
        
        # 准备请求参数字典
        request_data = {
            "parse_method": parse_method,        # 解析方法
            "is_json_md_dump": is_json_md_dump   # 是否保存JSON和MD文件
        }
        
        # 如果提供了模型JSON文件路径，且文件存在，则添加到请求参数中
        if model_json_path and os.path.exists(model_json_path):
            request_data["model_json_path"] = model_json_path
            logger.info(f"📋 使用模型配置文件: {model_json_path}")
        
        # =============================================
        # 第四步：准备文件上传
        # =============================================
        
        # 读取PDF文件内容并准备上传
        files = {}
        with open(pdf_path, 'rb') as pdf_file:
            # 以二进制模式读取PDF文件内容
            pdf_content = pdf_file.read()
            # 准备multipart/form-data格式的文件上传
            # 格式：(文件名, 文件内容, MIME类型)
            files['pdf_file'] = (os.path.basename(pdf_path), pdf_content, 'application/pdf')
        
        # 记录文件大小信息
        file_size_mb = len(pdf_content) / (1024 * 1024)
        logger.info(f"📊 PDF文件大小: {file_size_mb:.2f} MB")
        logger.info("🚀 开始调用远程API进行PDF解析...")
        
        # =============================================
        # 第五步：发送API请求
        # =============================================
        
        try:
            # 发送POST请求到API服务器
            response = requests.post(
                api_url,                    # API端点URL
                data=request_data,          # 请求参数
                files=files,                # 上传的文件
                timeout=300                 # 设置5分钟超时，PDF解析通常需要较长时间
            )
            
            # 检查HTTP响应状态，如果不是2xx状态码会抛出HTTPError异常
            response.raise_for_status()
            logger.info("✅ API请求发送成功，正在处理响应...")
            
        except requests.exceptions.Timeout:
            # 处理请求超时异常
            logger.error("⏰ API请求超时：PDF文件可能过大或服务器繁忙，请稍后重试")
            return None
            
        except requests.exceptions.ConnectionError:
            # 处理连接错误异常
            logger.error(f"🔌 无法连接到API服务: {api_base_url}")
            logger.error("请检查：1) 网络连接是否正常 2) API服务地址是否正确 3) 服务是否在线")
            return None
            
        except requests.exceptions.HTTPError as e:
            # 处理HTTP状态码错误
            logger.error(f"❌ API请求失败: HTTP {response.status_code}")
            logger.error(f"错误详情: {response.text}")
            return None
        
        # =============================================
        # 第六步：解析API响应
        # =============================================
        
        try:
            # 尝试解析JSON响应
            result_data = response.json()
            logger.info("🎉 API调用成功，开始处理返回结果")
            
            # 记录响应数据的基本信息
            if isinstance(result_data, dict):
                logger.info(f"📋 响应数据包含 {len(result_data)} 个字段")
            
        except json.JSONDecodeError:
            # 处理JSON解析错误
            logger.error("💥 API返回的数据格式不正确，无法解析JSON")
            logger.error(f"原始响应: {response.text[:500]}...")  # 只显示前500个字符
            return None
        
        # =============================================
        # 第七步：保存解析结果到本地
        # =============================================
        
        # 如果用户要求保存文件且保存操作成功
        if is_json_md_dump and _save_results_to_local(result_data, output_path, pdf_name):
            logger.info(f"💾 解析结果已成功保存到: {output_path}")
        elif is_json_md_dump:
            logger.warning("⚠️  保存解析结果时出现问题，但API调用成功")
        
        logger.info("🏁 PDF解析处理完成")
        return result_data
        
    except FileNotFoundError as e:
        # 处理文件不存在错误
        logger.error(f"📁 文件错误: {e}")
        return None
        
    except requests.RequestException as e:
        # 处理网络请求相关错误
        logger.error(f"🌐 网络请求错误: {e}")
        return None
        
    except Exception as e:
        # 处理其他未预期的错误
        logger.exception(f"💥 处理PDF时发生未知错误: {e}")
        return None


def _save_results_to_local(result_data: dict, output_path: str, pdf_name: str) -> bool:
    """
    将API返回的解析结果保存到本地文件系统
    
    该函数负责将API响应中的各种数据格式保存为对应的本地文件：
    - model_list -> {pdf_name}_model.json
    - content_list -> {pdf_name}_content_list.json  
    - markdown_content -> {pdf_name}.md
    - images -> images/ 目录下的图片文件
    
    Args:
        result_data (dict): API返回的完整解析结果数据
        output_path (str): 本地输出目录的完整路径
        pdf_name (str): PDF文件名（不含扩展名），用于生成输出文件名
    
    Returns:
        bool: 如果所有文件都成功保存返回True，否则返回False
    """
    try:
        saved_files = []  # 记录成功保存的文件
        
        # =============================================
        # 保存模型数据JSON文件
        # =============================================
        if 'model_list' in result_data:
            model_json_path = os.path.join(output_path, f"{pdf_name}_model.json")
            with open(model_json_path, 'w', encoding='utf-8') as f:
                # 使用ensure_ascii=False保证中文正确显示，indent=4美化格式
                json.dump(result_data['model_list'], f, ensure_ascii=False, indent=4)
            saved_files.append(model_json_path)
            logger.info(f"📄 模型数据已保存: {model_json_path}")
        
        # =============================================
        # 保存内容列表JSON文件
        # =============================================
        if 'content_list' in result_data:
            content_json_path = os.path.join(output_path, f"{pdf_name}_content_list.json")
            with open(content_json_path, 'w', encoding='utf-8') as f:
                json.dump(result_data['content_list'], f, ensure_ascii=False, indent=4)
            saved_files.append(content_json_path)
            logger.info(f"📋 内容列表已保存: {content_json_path}")
        
        # =============================================
        # 保存Markdown格式文件
        # =============================================
        if 'markdown_content' in result_data:
            md_path = os.path.join(output_path, f"{pdf_name}.md")
            with open(md_path, 'w', encoding='utf-8') as f:
                f.write(result_data['markdown_content'])
            saved_files.append(md_path)
            logger.info(f"📝 Markdown文件已保存: {md_path}")
        
        # =============================================
        # 保存图片文件（如果API返回了图片数据）
        # =============================================
        if 'images' in result_data and result_data['images']:
            images_dir = os.path.join(output_path, 'images')
            image_count = _save_images(result_data['images'], images_dir)
            if image_count > 0:
                logger.info(f"🖼️  成功保存 {image_count} 个图片文件到: {images_dir}")
        
        # 汇总保存结果
        if saved_files:
            logger.info(f"✅ 共保存 {len(saved_files)} 个文件")
            return True
        else:
            logger.warning("⚠️  API响应中没有找到可保存的数据")
            return False
        
    except Exception as e:
        logger.error(f"💾 保存结果文件时发生错误: {e}")
        return False


def _save_images(images_data: dict, images_dir: str) -> int:
    """
    保存PDF解析过程中提取的图片文件到本地目录
    
    支持的图片数据格式：
    1. Base64编码的字符串（需要解码）
    2. 原始字节数据（直接保存）
    
    Args:
        images_data (dict): 包含图片数据的字典，键为图片文件名，值为图片数据
        images_dir (str): 图片保存的目标目录路径
    
    Returns:
        int: 成功保存的图片文件数量
    """
    try:
        # 确保图片目录存在
        os.makedirs(images_dir, exist_ok=True)
        
        saved_count = 0  # 记录成功保存的图片数量
        
        # 遍历所有图片数据
        for image_name, image_content in images_data.items():
            try:
                image_path = os.path.join(images_dir, image_name)
                
                # =============================================
                # 处理不同格式的图片数据
                # =============================================
                
                # 如果图片内容是字符串，假定为base64编码，需要解码
                if isinstance(image_content, str):
                    import base64
                    # 解码base64字符串为字节数据
                    image_content = base64.b64decode(image_content)
                    logger.debug(f"🔄 已解码base64图片: {image_name}")
                
                # 将图片数据写入文件
                with open(image_path, 'wb') as f:
                    f.write(image_content)
                
                # 记录文件大小信息
                file_size_kb = len(image_content) / 1024
                logger.info(f"🖼️  图片已保存: {image_name} ({file_size_kb:.1f} KB)")
                saved_count += 1
                
            except Exception as e:
                logger.error(f"❌ 保存图片失败 {image_name}: {e}")
                continue
        
        return saved_count
        
    except Exception as e:
        logger.error(f"💥 保存图片过程中发生错误: {e}")
        return 0


def batch_pdf_parse(
    pdf_directory: str,
    parse_method: str = 'auto',
    output_dir: str = None,
    # =============================================
    # 批量处理时也需要确保API地址正确
    # =============================================
    api_base_url: str = "https://d07031108-mineru070310-318-2zhtpekl-8000.550c.cloud"
) -> dict:
    """
    批量处理指定目录中的所有PDF文件
    
    该函数会自动扫描目录中的所有PDF文件，并逐一调用API进行处理。
    适用于需要批量转换大量PDF文件的场景。
    
    处理流程：
    1. 扫描目录获取所有PDF文件
    2. 逐个调用pdf_parse_main函数处理
    3. 统计处理结果并返回汇总信息
    
    Args:
        pdf_directory (str): 包含PDF文件的源目录路径
        parse_method (str): 解析方法，对所有文件使用相同的方法
        output_dir (str): 输出根目录，如果为None则在每个PDF同级目录创建输出
        api_base_url (str): API服务地址
    
    Returns:
        dict: 包含处理统计结果的字典：
              - success: 成功处理的文件数量
              - failed: 处理失败的文件数量  
              - total: 总文件数量
    """
    
    # =============================================
    # 输入验证和初始化
    # =============================================
    
    # 检查源目录是否存在
    if not os.path.exists(pdf_directory):
        logger.error(f"📁 批量处理失败：目录不存在 -> {pdf_directory}")
        return {"success": 0, "failed": 0, "total": 0}
    
    # 扫描目录中的所有PDF文件（不区分大小写）
    pdf_files = [f for f in os.listdir(pdf_directory) 
                 if f.lower().endswith('.pdf')]
    
    # 如果没有找到PDF文件
    if not pdf_files:
        logger.warning(f"📂 目录中没有找到PDF文件: {pdf_directory}")
        return {"success": 0, "failed": 0, "total": 0}
    
    # 初始化计数器
    success_count = 0   # 成功处理的文件数
    failed_count = 0    # 处理失败的文件数
    total_count = len(pdf_files)  # 总文件数
    
    # 记录批量处理开始信息
    logger.info(f"🚀 开始批量处理，共发现 {total_count} 个PDF文件")
    logger.info(f"📁 源目录: {pdf_directory}")
    logger.info(f"🔧 使用解析方法: {parse_method}")
    
    # =============================================
    # 逐个处理PDF文件
    # =============================================
    
    for i, pdf_file in enumerate(pdf_files, 1):
        # 构建完整的PDF文件路径
        pdf_path = os.path.join(pdf_directory, pdf_file)
        
        # 记录当前处理进度
        logger.info(f"📄 正在处理第 {i}/{total_count} 个文件: {pdf_file}")
        
        try:
            # 调用主处理函数
            result = pdf_parse_main(
                pdf_path=pdf_path,
                parse_method=parse_method,
                output_dir=output_dir,
                api_base_url=api_base_url
            )
            
            # 检查处理结果
            if result is not None:
                success_count += 1
                logger.info(f"✅ 文件处理成功: {pdf_file}")
            else:
                failed_count += 1
                logger.error(f"❌ 文件处理失败: {pdf_file}")
                
        except Exception as e:
            # 处理单个文件时的异常
            failed_count += 1
            logger.error(f"💥 处理文件时发生异常 {pdf_file}: {e}")
            continue
    
    # =============================================
    # 汇总处理结果
    # =============================================
    
    result_summary = {
        "success": success_count,
        "failed": failed_count,
        "total": total_count
    }
    
    # 计算成功率
    success_rate = (success_count / total_count * 100) if total_count > 0 else 0
    
    # 记录最终统计结果
    logger.info("=" * 50)
    logger.info("📊 批量处理完成统计:")
    logger.info(f"   ✅ 成功: {success_count}/{total_count} ({success_rate:.1f}%)")
    logger.info(f"   ❌ 失败: {failed_count}/{total_count}")
    logger.info("=" * 50)
    
    return result_summary


# =============================================
# 程序主入口和使用示例
# =============================================

if __name__ == '__main__':
    """
    程序主入口：演示如何使用PDF解析API客户端
    
    使用说明：
    1. 确保已安装依赖包：pip install loguru requests
    2. 修改下面的PDF文件路径为你的实际文件
    3. 根据需要调整API服务地址
    4. 运行程序：python pdf_parse_api_client_detailed.py
    """
    
    # =============================================
    # 🔧 配置区域 - 请根据实际情况修改以下参数
    # =============================================
    
    # ⚠️  重要：修改为你的PDF文件路径
    # 支持绝对路径和相对路径
    # 示例：
    # - 相对路径: "document.pdf" 或 "./files/document.pdf"
    # - 绝对路径: "C:/Users/Username/Documents/document.pdf"
    pdf_path = "book.pdf"  # 👈 请修改这里的文件名
    
    # API服务配置（如果服务地址变更，请同时修改函数参数中的默认值）
    api_server = "https://d07031108-mineru070310-318-2zhtpekl-8000.550c.cloud"
    
    # 输出目录配置
    output_directory = "./output"  # 👈 可以修改输出目录路径
    
    # =============================================
    # 单个文件处理示例
    # =============================================
    
    logger.info("🚀 PDF解析API客户端启动")
    logger.info(f"🎯 目标文件: {pdf_path}")
    
    # 检查PDF文件是否存在
    if os.path.exists(pdf_path):
        logger.info("📁 找到目标PDF文件，开始处理...")
        
        # 调用主处理函数
        result = pdf_parse_main(
            pdf_path=pdf_path,              # PDF文件路径
            parse_method="auto",            # 解析方法：auto/ocr/txt
            output_dir=output_directory,    # 输出目录
            is_json_md_dump=True,          # 保存JSON和MD文件
            api_base_url=api_server         # API服务地址
        )
        
        # 检查处理结果
        if result:
            logger.info("🎉 PDF处理完成！")
            logger.info(f"📁 结果文件保存在: {output_directory}")
            
            # 如果需要，可以进一步处理返回的结果数据
            if isinstance(result, dict):
                logger.info(f"📋 解析结果包含 {len(result)} 个数据字段")
        else:
            logger.error("❌ PDF处理失败，请检查日志信息")
            
    else:
        # 文件不存在的处理
        logger.warning(f"⚠️  PDF文件不存在: {pdf_path}")
        logger.info("💡 解决方案:")
        logger.info("   1. 检查文件路径是否正确")
        logger.info("   2. 确保文件在当前目录下")
        logger.info("   3. 修改代码中的 pdf_path 变量")
    
    # =============================================
    # 批量处理示例（默认注释，需要时取消注释）
    # =============================================
    
    # 如果你需要批量处理多个PDF文件，取消下面代码的注释：
    
    """
    # 批量处理配置
    batch_input_dir = "./pdf_files"      # 👈 包含多个PDF文件的目录
    batch_output_dir = "./batch_output"  # 👈 批量处理的输出目录
    
    logger.info("📚 开始批量处理示例...")
    
    # 执行批量处理
    batch_result = batch_pdf_parse(
        pdf_directory=batch_input_dir,    # 输入目录
        parse_method="auto",              # 解析方法
        output_dir=batch_output_dir,      # 输出目录
        api_base_url=api_server           # API服务地址
    )
    
    # 显示批量处理结果
    logger.info(f"📊 批量处理结果: {batch_result}")
    """
    
    logger.info("🏁 程序执行完成")


# =============================================
# 依赖包安装说明
# =============================================
"""
运行本程序前，请确保安装以下Python包：

pip install loguru requests

或者使用conda：

conda install loguru requests -y

如果在安装过程中遇到问题，可以尝试：
1. 更新pip: python -m pip install --upgrade pip
2. 使用国内镜像: pip install -i https://pypi.tuna.tsinghua.edu.cn/simple loguru requests
""" 