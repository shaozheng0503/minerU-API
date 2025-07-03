import os
import json
import requests
from loguru import logger
from typing import Optional


def pdf_parse_main(
    pdf_path: str,
    parse_method: str = 'auto',
    model_json_path: str = None,
    is_json_md_dump: bool = True,
    output_dir: str = None,
    api_base_url: str = "https://d07031108-mineru070310-318-2zhtpekl-8000.550c.cloud"
):
    """
    通过远程API执行PDF转换到JSON、MD的过程
    
    Args:
        pdf_path (str): PDF文件的完整路径
        parse_method (str): 解析方法，支持 'auto'、'ocr'、'txt' 三种模式，默认为 'auto'
                           - auto: 自动选择最佳解析方式
                           - ocr: 使用OCR光学字符识别
                           - txt: 提取文本内容
        model_json_path (str): 预训练模型数据文件路径（可选）
        is_json_md_dump (bool): 是否将解析结果保存为JSON和Markdown文件，默认为True
        output_dir (str): 输出目录路径，如果为None则使用PDF文件同级目录
        api_base_url (str): API服务的基础URL地址
    
    Returns:
        dict: 包含解析结果的字典，如果失败则返回None
    
    Raises:
        FileNotFoundError: 当PDF文件不存在时抛出
        requests.RequestException: 当API调用失败时抛出
    """
    try:
        # 检查PDF文件是否存在
        if not os.path.exists(pdf_path):
            logger.error(f"PDF文件不存在: {pdf_path}")
            raise FileNotFoundError(f"PDF文件不存在: {pdf_path}")
        
        # 准备输出目录结构
        pdf_name = os.path.basename(pdf_path).split(".")[0]
        if output_dir:
            output_path = os.path.join(output_dir, pdf_name)
        else:
            # 如果没有指定输出目录，使用PDF文件所在目录
            pdf_path_parent = os.path.dirname(pdf_path)
            output_path = os.path.join(pdf_path_parent, pdf_name)
        
        # 创建输出目录
        os.makedirs(output_path, exist_ok=True)
        output_image_path = os.path.join(output_path, 'images')
        os.makedirs(output_image_path, exist_ok=True)
        
        logger.info(f"开始处理PDF文件: {pdf_path}")
        logger.info(f"使用解析方法: {parse_method}")
        logger.info(f"输出目录: {output_path}")
        
        # 准备API请求
        api_url = f"{api_base_url}/projects/pdf_parse_main"
        
        # 准备请求参数
        request_data = {
            "parse_method": parse_method,
            "is_json_md_dump": is_json_md_dump
        }
        
        # 如果提供了模型JSON路径，添加到请求中
        if model_json_path and os.path.exists(model_json_path):
            request_data["model_json_path"] = model_json_path
            logger.info(f"使用模型文件: {model_json_path}")
        
        # 准备文件上传
        files = {}
        with open(pdf_path, 'rb') as pdf_file:
            # 读取PDF文件内容
            pdf_content = pdf_file.read()
            files['pdf_file'] = (os.path.basename(pdf_path), pdf_content, 'application/pdf')
        
        logger.info("开始调用远程API进行PDF解析...")
        
        # 发送API请求
        try:
            response = requests.post(
                api_url,
                data=request_data,
                files=files,
                timeout=300  # 设置5分钟超时，PDF解析可能需要较长时间
            )
            
            # 检查响应状态
            response.raise_for_status()
            
        except requests.exceptions.Timeout:
            logger.error("API请求超时，PDF文件可能过大或服务繁忙")
            return None
        except requests.exceptions.ConnectionError:
            logger.error(f"无法连接到API服务: {api_base_url}")
            return None
        except requests.exceptions.HTTPError as e:
            logger.error(f"API请求失败: HTTP {response.status_code} - {response.text}")
            return None
        
        # 解析API响应
        try:
            result_data = response.json()
            logger.info("API调用成功，开始处理返回结果")
        except json.JSONDecodeError:
            logger.error("API返回的数据格式不正确，无法解析JSON")
            return None
        
        # 保存解析结果到本地文件
        if is_json_md_dump and _save_results_to_local(result_data, output_path, pdf_name):
            logger.info(f"解析结果已保存到: {output_path}")
        
        logger.info("PDF解析完成")
        return result_data
        
    except FileNotFoundError as e:
        logger.error(f"文件错误: {e}")
        return None
    except requests.RequestException as e:
        logger.error(f"网络请求错误: {e}")
        return None
    except Exception as e:
        logger.exception(f"处理PDF时发生未知错误: {e}")
        return None


def _save_results_to_local(result_data: dict, output_path: str, pdf_name: str) -> bool:
    """
    将API返回的结果保存到本地文件
    
    Args:
        result_data (dict): API返回的解析结果数据
        output_path (str): 输出目录路径
        pdf_name (str): PDF文件名（不含扩展名）
    
    Returns:
        bool: 保存成功返回True，失败返回False
    """
    try:
        # 保存模型数据JSON文件
        if 'model_list' in result_data:
            model_json_path = os.path.join(output_path, f"{pdf_name}_model.json")
            with open(model_json_path, 'w', encoding='utf-8') as f:
                json.dump(result_data['model_list'], f, ensure_ascii=False, indent=4)
            logger.info(f"模型数据已保存: {model_json_path}")
        
        # 保存内容列表JSON文件
        if 'content_list' in result_data:
            content_json_path = os.path.join(output_path, f"{pdf_name}_content_list.json")
            with open(content_json_path, 'w', encoding='utf-8') as f:
                json.dump(result_data['content_list'], f, ensure_ascii=False, indent=4)
            logger.info(f"内容列表已保存: {content_json_path}")
        
        # 保存Markdown文件
        if 'markdown_content' in result_data:
            md_path = os.path.join(output_path, f"{pdf_name}.md")
            with open(md_path, 'w', encoding='utf-8') as f:
                f.write(result_data['markdown_content'])
            logger.info(f"Markdown文件已保存: {md_path}")
        
        # 保存图片文件（如果有）
        if 'images' in result_data:
            images_dir = os.path.join(output_path, 'images')
            _save_images(result_data['images'], images_dir)
        
        return True
        
    except Exception as e:
        logger.error(f"保存结果文件时发生错误: {e}")
        return False


def _save_images(images_data: dict, images_dir: str) -> None:
    """
    保存解析过程中提取的图片文件
    
    Args:
        images_data (dict): 包含图片数据的字典
        images_dir (str): 图片保存目录
    """
    try:
        os.makedirs(images_dir, exist_ok=True)
        
        for image_name, image_content in images_data.items():
            image_path = os.path.join(images_dir, image_name)
            
            # 如果图片内容是base64编码，需要先解码
            if isinstance(image_content, str):
                import base64
                image_content = base64.b64decode(image_content)
            
            with open(image_path, 'wb') as f:
                f.write(image_content)
            
            logger.info(f"图片已保存: {image_path}")
            
    except Exception as e:
        logger.error(f"保存图片时发生错误: {e}")


def batch_pdf_parse(
    pdf_directory: str,
    parse_method: str = 'auto',
    output_dir: str = None,
    api_base_url: str = "https://d07031108-mineru070310-318-2zhtpekl-8000.550c.cloud"
) -> dict:
    """
    批量处理目录中的所有PDF文件
    
    Args:
        pdf_directory (str): 包含PDF文件的目录路径
        parse_method (str): 解析方法，默认为'auto'
        output_dir (str): 输出目录，如果为None则在每个PDF同级目录创建
        api_base_url (str): API服务地址
    
    Returns:
        dict: 包含处理结果统计的字典
    """
    if not os.path.exists(pdf_directory):
        logger.error(f"目录不存在: {pdf_directory}")
        return {"success": 0, "failed": 0, "total": 0}
    
    # 获取目录中所有PDF文件
    pdf_files = [f for f in os.listdir(pdf_directory) if f.lower().endswith('.pdf')]
    
    if not pdf_files:
        logger.warning(f"目录中没有找到PDF文件: {pdf_directory}")
        return {"success": 0, "failed": 0, "total": 0}
    
    success_count = 0
    failed_count = 0
    total_count = len(pdf_files)
    
    logger.info(f"开始批量处理，共找到 {total_count} 个PDF文件")
    
    for i, pdf_file in enumerate(pdf_files, 1):
        pdf_path = os.path.join(pdf_directory, pdf_file)
        logger.info(f"正在处理第 {i}/{total_count} 个文件: {pdf_file}")
        
        try:
            result = pdf_parse_main(
                pdf_path=pdf_path,
                parse_method=parse_method,
                output_dir=output_dir,
                api_base_url=api_base_url
            )
            
            if result is not None:
                success_count += 1
                logger.info(f"文件处理成功: {pdf_file}")
            else:
                failed_count += 1
                logger.error(f"文件处理失败: {pdf_file}")
                
        except Exception as e:
            failed_count += 1
            logger.error(f"处理文件时发生异常 {pdf_file}: {e}")
    
    result_summary = {
        "success": success_count,
        "failed": failed_count,
        "total": total_count
    }
    
    logger.info(f"批量处理完成: 成功 {success_count}/{total_count}, 失败 {failed_count}/{total_count}")
    return result_summary


# 使用示例和主程序入口
if __name__ == '__main__':
    # 单个文件处理示例
    pdf_path = "book.pdf"
    
    # 检查示例文件是否存在
    if os.path.exists(pdf_path):
        logger.info("开始处理示例PDF文件")
        result = pdf_parse_main(
            pdf_path=pdf_path,
            parse_method="auto",  # 使用自动解析模式
            output_dir="./output",  # 指定输出目录
            is_json_md_dump=True  # 保存JSON和MD文件
        )
        
        if result:
            logger.info("PDF处理完成，结果已保存到output目录")
        else:
            logger.error("PDF处理失败")
    else:
        logger.warning(f"示例文件不存在: {pdf_path}")
        logger.info("请将PDF文件放在当前目录下，或修改pdf_path变量")
    
    # 批量处理示例（注释掉，需要时取消注释）
    # batch_result = batch_pdf_parse(
    #     pdf_directory="./pdf_files",
    #     parse_method="auto",
    #     output_dir="./batch_output"
    # )
    # logger.info(f"批量处理结果: {batch_result}") 