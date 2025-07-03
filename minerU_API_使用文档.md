# minerU API 使用文档

## 1. 概述

minerU 是一个强大的 PDF 解析服务，提供了将 PDF 文件转换为 JSON 和 Markdown 格式的功能。本文档详细介绍了如何使用 minerU API 进行 PDF 解析。

### 1.1 API 服务地址

- **服务地址**: https://d07031108-mineru070310-318-2zhtpekl-8000.550c.cloud
- **API 文档**: https://d07031108-mineru070310-318-2zhtpekl-8000.550c.cloud/docs

### 1.2 主要功能

- PDF 文件解析为 JSON 格式
- PDF 文件转换为 Markdown 格式
- 支持多种解析方法（auto、ocr、txt）
- 支持自定义模型数据文件
- 灵活的输出目录配置

## 2. API 端点详情

### 2.1 PDF 解析端点

- **端点**: `POST /pdf_parse`
- **描述**: 将PDF文件转换为JSON和MD格式，并输出到指定目录

### 2.2 请求参数

| 参数名 | 类型 | 位置 | 默认值 | 描述 |
|--------|------|------|--------|------|
| `pdf_file` | file | form-data | - | **必需**，要解析的PDF文件 |
| `parse_method` | string | query | auto | 解析方法，可选值：auto、ocr、txt |
| `model_json_path` | string | query | - | 模型数据文件路径，为空则使用内置模型 |
| `is_json_md_dump` | boolean | query | true | 是否将解析数据写入.json和.md文件 |
| `output_dir` | string | query | output | 结果输出目录 |

## 3. Python 示例程序

### 3.1 基础示例

```python
import requests
import os
from pathlib import Path

def parse_pdf_basic(pdf_file_path, api_base_url="https://d07031108-mineru070310-318-2zhtpekl-8000.550c.cloud"):
    """
    基础 PDF 解析示例
    
    Args:
        pdf_file_path (str): PDF 文件路径
        api_base_url (str): API 服务地址
        
    Returns:
        dict: API 响应结果
    """
    # 检查文件是否存在
    if not os.path.exists(pdf_file_path):
        raise FileNotFoundError(f"PDF 文件不存在: {pdf_file_path}")
    
    # API 端点
    url = f"{api_base_url}/pdf_parse"
    
    # 打开并准备文件
    with open(pdf_file_path, 'rb') as pdf_file:
        files = {
            'pdf_file': ('document.pdf', pdf_file, 'application/pdf')
        }
        
        # 发送请求
        response = requests.post(url, files=files)
    
    # 检查响应状态
    if response.status_code == 200:
        return response.json()
    else:
        raise Exception(f"API 请求失败: {response.status_code}, {response.text}")

# 使用示例
if __name__ == "__main__":
    try:
        result = parse_pdf_basic("./book.pdf")
        print("✅ PDF 解析成功!")
        print(f"📄 结果: {result}")
    except Exception as e:
        print(f"❌ 解析失败: {e}")
```

### 3.2 完整配置示例

```python
import requests
import os
import json
from datetime import datetime

class MinerUClient:
    """minerU API 客户端"""
    
    def __init__(self, base_url="https://d07031108-mineru070310-318-2zhtpekl-8000.550c.cloud"):
        self.base_url = base_url
        self.session = requests.Session()
    
    def parse_pdf(self, 
                  pdf_file_path,
                  parse_method="auto", 
                  model_json_path="",
                  is_json_md_dump=True,
                  output_dir="output"):
        """
        解析 PDF 文件
        
        Args:
            pdf_file_path (str): PDF 文件路径
            parse_method (str): 解析方法 ("auto", "ocr", "txt")
            model_json_path (str): 模型数据文件路径
            is_json_md_dump (bool): 是否输出 JSON 和 MD 文件
            output_dir (str): 输出目录
            
        Returns:
            dict: 解析结果
        """
        
        # 验证解析方法
        valid_methods = ["auto", "ocr", "txt"]
        if parse_method not in valid_methods:
            raise ValueError(f"无效的解析方法: {parse_method}，有效选项: {valid_methods}")
        
        # 检查文件
        if not os.path.exists(pdf_file_path):
            raise FileNotFoundError(f"PDF 文件不存在: {pdf_file_path}")
        
        # 构建请求
        url = f"{self.base_url}/pdf_parse"
        
        # 查询参数
        params = {
            "parse_method": parse_method,
            "is_json_md_dump": is_json_md_dump,
            "output_dir": output_dir
        }
        
        # 如果指定了模型路径，添加到参数中
        if model_json_path:
            params["model_json_path"] = model_json_path
        
        # 准备文件
        file_name = os.path.basename(pdf_file_path)
        with open(pdf_file_path, 'rb') as pdf_file:
            files = {
                'pdf_file': (file_name, pdf_file, 'application/pdf')
            }
            
            print(f"🚀 开始解析 PDF: {file_name}")
            print(f"📋 解析方法: {parse_method}")
            print(f"📁 输出目录: {output_dir}")
            
            # 发送请求
            response = self.session.post(url, files=files, params=params)
        
        # 处理响应
        if response.status_code == 200:
            result = response.json()
            print("✅ PDF 解析完成!")
            return result
        elif response.status_code == 422:
            error_detail = response.json()
            raise ValueError(f"请求参数错误: {error_detail}")
        else:
            raise Exception(f"API 请求失败: {response.status_code}, {response.text}")
    
    def parse_with_retry(self, pdf_file_path, max_retries=3):
        """
        带重试机制的解析方法
        
        Args:
            pdf_file_path (str): PDF 文件路径
            max_retries (int): 最大重试次数
            
        Returns:
            dict: 解析结果
        """
        methods = ["auto", "txt", "ocr"]  # 按优先级排序
        
        for attempt in range(max_retries):
            method = methods[attempt % len(methods)]
            try:
                print(f"🔄 第 {attempt + 1} 次尝试，使用方法: {method}")
                return self.parse_pdf(pdf_file_path, parse_method=method)
            except Exception as e:
                print(f"⚠️ 第 {attempt + 1} 次尝试失败: {e}")
                if attempt == max_retries - 1:
                    raise Exception(f"所有重试尝试均失败，最后错误: {e}")

# 使用示例
def main():
    """主函数示例"""
    
    # 创建客户端
    client = MinerUClient()
    
    # 示例 1: 基础解析
    print("=" * 50)
    print("示例 1: 基础 PDF 解析")
    print("=" * 50)
    
    try:
        result1 = client.parse_pdf(
            pdf_file_path="./book.pdf",
            parse_method="auto",
            output_dir="output_basic"
        )
        print(f"🎉 基础解析成功: {result1}")
    except Exception as e:
        print(f"❌ 基础解析失败: {e}")
    
    # 示例 2: OCR 解析
    print("\n" + "=" * 50)
    print("示例 2: OCR 解析模式")
    print("=" * 50)
    
    try:
        result2 = client.parse_pdf(
            pdf_file_path="./GPU-Performance-Background-User-Guide 1-mono.pdf",
            parse_method="ocr",
            output_dir="output_ocr",
            is_json_md_dump=True
        )
        print(f"🎉 OCR 解析成功: {result2}")
    except Exception as e:
        print(f"❌ OCR 解析失败: {e}")
    
    # 示例 3: 带重试的解析
    print("\n" + "=" * 50)
    print("示例 3: 带重试机制的解析")
    print("=" * 50)
    
    try:
        result3 = client.parse_with_retry("./book.pdf")
        print(f"🎉 重试解析成功: {result3}")
    except Exception as e:
        print(f"❌ 重试解析失败: {e}")

if __name__ == "__main__":
    main()
```

### 3.3 异步解析示例

```python
import asyncio
import aiohttp
import aiofiles
import os

class AsyncMinerUClient:
    """异步 minerU API 客户端"""
    
    def __init__(self, base_url="https://d07031108-mineru070310-318-2zhtpekl-8000.550c.cloud"):
        self.base_url = base_url
    
    async def parse_pdf_async(self, pdf_file_path, parse_method="auto"):
        """
        异步解析 PDF 文件
        
        Args:
            pdf_file_path (str): PDF 文件路径
            parse_method (str): 解析方法
            
        Returns:
            dict: 解析结果
        """
        url = f"{self.base_url}/pdf_parse"
        
        async with aiohttp.ClientSession() as session:
            # 读取文件
            async with aiofiles.open(pdf_file_path, 'rb') as pdf_file:
                file_content = await pdf_file.read()
            
            # 准备表单数据
            data = aiohttp.FormData()
            data.add_field('pdf_file', 
                          file_content, 
                          filename=os.path.basename(pdf_file_path),
                          content_type='application/pdf')
            
            # 查询参数
            params = {"parse_method": parse_method}
            
            # 发送请求
            async with session.post(url, data=data, params=params) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    error_text = await response.text()
                    raise Exception(f"异步请求失败: {response.status}, {error_text}")

# 异步使用示例
async def async_main():
    """异步主函数"""
    client = AsyncMinerUClient()
    
    try:
        result = await client.parse_pdf_async("./book.pdf", "auto")
        print(f"🎉 异步解析成功: {result}")
    except Exception as e:
        print(f"❌ 异步解析失败: {e}")

# 运行异步示例
# asyncio.run(async_main())
```

## 4. 示例输出结果

### 4.1 成功响应示例

```json
{
  "status": "success",
  "message": "PDF解析完成",
  "output_path": "output/book",
  "files_generated": [
    "output/book/book.md",
    "output/book/book_stage1.json",
    "output/book/book_stage2.json", 
    "output/book/book_stage3.json"
  ],
  "processing_time": "12.34秒",
  "pages_processed": 25,
  "parse_method_used": "auto"
}
```

### 4.2 生成的 Markdown 文件示例

```markdown
# 文档标题

## 第一章 概述

这是从PDF中提取的文本内容...

### 1.1 子章节

详细内容...

## 第二章 详细说明

更多内容...

**表格示例:**

| 列1 | 列2 | 列3 |
|-----|-----|-----|
| 数据1 | 数据2 | 数据3 |
| 数据4 | 数据5 | 数据6 |
```

### 4.3 生成的 JSON 文件示例

```json
{
  "document_info": {
    "title": "文档标题",
    "pages": 25,
    "creation_date": "2024-01-15",
    "parse_method": "auto"
  },
  "content": [
    {
      "page": 1,
      "type": "heading",
      "level": 1,
      "text": "文档标题",
      "bbox": [100, 750, 500, 780]
    },
    {
      "page": 1,
      "type": "paragraph",
      "text": "这是第一段内容...",
      "bbox": [100, 700, 500, 730]
    },
    {
      "page": 2,
      "type": "table",
      "data": [
        ["列1", "列2", "列3"],
        ["数据1", "数据2", "数据3"]
      ],
      "bbox": [100, 400, 500, 600]
    }
  ],
  "metadata": {
    "processing_time": "12.34",
    "total_words": 1234,
    "total_characters": 5678
  }
}
```

### 4.4 错误响应示例

```json
{
  "detail": [
    {
      "loc": ["body", "pdf_file"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

## 5. 最佳实践

### 5.1 解析方法选择

- **auto**: 适用于大多数PDF文档，系统自动选择最佳解析方法
- **ocr**: 适用于扫描版PDF或图片PDF，使用光学字符识别
- **txt**: 适用于文本型PDF，直接提取文本内容

### 5.2 错误处理

```python
def robust_pdf_parse(pdf_path):
    """健壮的PDF解析函数"""
    client = MinerUClient()
    
    try:
        # 首先尝试 auto 方法
        return client.parse_pdf(pdf_path, parse_method="auto")
    except Exception as auto_error:
        print(f"Auto方法失败: {auto_error}")
        
        try:
            # 尝试 OCR 方法
            return client.parse_pdf(pdf_path, parse_method="ocr")
        except Exception as ocr_error:
            print(f"OCR方法失败: {ocr_error}")
            
            # 最后尝试 txt 方法
            return client.parse_pdf(pdf_path, parse_method="txt")
```

### 5.3 大文件处理建议

- 对于大型PDF文件，建议使用 `ocr` 方法并设置较长的超时时间
- 考虑将大文件分割成较小的部分进行处理
- 监控内存使用情况，避免内存不足

## 6. 常见问题解答

### 6.1 支持的文件格式

- 支持标准PDF格式
- 支持加密PDF（需要密码）
- 支持扫描版PDF（通过OCR）

### 6.2 输出文件说明

- `*.md`: Markdown格式的文档内容
- `*_stage1.json`: 原始提取数据
- `*_stage2.json`: 处理后的结构化数据
- `*_stage3.json`: 最终格式化数据

### 6.3 性能优化

- 小文件（<10MB）: 使用 auto 方法
- 中等文件（10-50MB）: 使用 txt 方法
- 大文件（>50MB）: 使用 ocr 方法，分批处理

## 7. 联系与支持

- **API文档**: https://d07031108-mineru070310-318-2zhtpekl-8000.550c.cloud/docs
- **服务状态**: 24/7 在线服务
- **技术支持**: 通过API文档页面获取更多信息

---

*最后更新时间: 2024年1月* 