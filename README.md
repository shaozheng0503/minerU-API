# minerU PDF解析工具集

## 🚀 项目简介

minerU 是一个功能强大的PDF解析工具集，提供多种方式将PDF文件转换为JSON和Markdown格式。本项目包含API客户端程序、详细的使用文档，以及音频识别API的使用指南。

## 📋 功能特性

### PDF解析功能
- ✅ **多种解析模式**：支持 auto（自动）、ocr（光学字符识别）、txt（文本提取）三种解析方法
- ✅ **多格式输出**：生成JSON、Markdown、图片等多种格式文件
- ✅ **批量处理**：支持批量处理多个PDF文件
- ✅ **详细日志**：提供详细的处理日志和进度信息
- ✅ **错误处理**：完善的异常处理和重试机制

### 音频识别功能
- ✅ **实时语音识别**：基于FunASR的实时语音识别服务
- ✅ **WebSocket通信**：支持流式音频处理
- ✅ **多种模式**：支持2pass、online、offline三种识别模式
- ✅ **热词配置**：支持自定义热词提升识别准确度

## 📁 项目结构

```
minerU/
├── README.md                          # 项目说明文档
├── minerU_API_使用文档.md             # minerU API详细使用文档
├── FunASR_API_使用文档.md              # FunASR语音识别API使用文档
├── pdf_parse_api_client.py            # 基础PDF解析API客户端
├── pdf_parse_api_client_detailed.py   # 详细注释版PDF解析客户端
├── book.pdf                           # 示例PDF文件
└── GPU-Performance-Background-User-Guide 1-mono.pdf  # 示例PDF文件
```

## 🛠️ 安装依赖

### Python依赖包

```bash
# 使用pip安装
pip install loguru requests

# 或使用conda安装
conda install loguru requests -y

# 如果网络较慢，可使用国内镜像
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple loguru requests
```

### 系统要求

- Python 3.7+
- Windows/Linux/macOS
- 稳定的网络连接（用于API调用）

## 🚀 快速开始

### 1. PDF解析 - 基础使用

```python
from pdf_parse_api_client import pdf_parse_main

# 解析单个PDF文件
result = pdf_parse_main(
    pdf_path="book.pdf",          # PDF文件路径
    parse_method="auto",          # 解析方法
    output_dir="./output",        # 输出目录
    is_json_md_dump=True         # 保存JSON和MD文件
)

if result:
    print("✅ PDF解析成功！")
else:
    print("❌ PDF解析失败！")
```

### 2. PDF解析 - 详细配置

```python
from pdf_parse_api_client_detailed import pdf_parse_main, batch_pdf_parse

# 单个文件解析（带详细日志）
result = pdf_parse_main(
    pdf_path="document.pdf",
    parse_method="auto",
    output_dir="./output",
    api_base_url="https://d07031108-mineru070310-318-2zhtpekl-8000.550c.cloud"
)

# 批量处理
batch_result = batch_pdf_parse(
    pdf_directory="./pdf_files",     # 包含PDF文件的目录
    parse_method="auto",             # 解析方法
    output_dir="./batch_output"      # 批量输出目录
)
```

### 3. 直接运行

```bash
# 运行基础版客户端
python pdf_parse_api_client.py

# 运行详细版客户端
python pdf_parse_api_client_detailed.py
```

## 📚 详细文档

### PDF解析API文档
- 📖 [minerU API 使用文档](./minerU_API_使用文档.md) - 详细的API接口说明和Python示例
- 🔧 支持的解析方法：`auto`（推荐）、`ocr`、`txt`
- 📊 输出格式：JSON、Markdown、图片文件

### 语音识别API文档
- 📖 [FunASR API 使用文档](./FunASR_API_使用文档.md) - 实时语音识别API使用指南
- 🎤 支持实时流式语音识别
- 🌐 WebSocket通信协议

## ⚙️ 配置说明

### API服务地址配置

在使用前，请确认API服务地址：

```python
# 默认服务地址
api_base_url = "https://d07031108-mineru070310-318-2zhtpekl-8000.550c.cloud"

# 本地服务地址（如果自行部署）
api_base_url = "http://localhost:8000"
```

### 文件路径配置

```python
# 👈 需要修改的位置
pdf_path = "your_file.pdf"           # 修改为您的PDF文件路径
output_directory = "./output"        # 修改输出目录路径
```

## 📖 使用示例

### 示例1：基础PDF解析

```python
import os
from pdf_parse_api_client import pdf_parse_main

# 检查文件存在
pdf_file = "book.pdf"
if os.path.exists(pdf_file):
    result = pdf_parse_main(
        pdf_path=pdf_file,
        parse_method="auto",
        output_dir="./output"
    )
    print(f"解析结果: {result}")
```

### 示例2：批量处理

```python
from pdf_parse_api_client_detailed import batch_pdf_parse

# 批量处理目录中的所有PDF
result = batch_pdf_parse(
    pdf_directory="./documents",
    parse_method="auto",
    output_dir="./results"
)

print(f"处理统计: 成功{result['success']}, 失败{result['failed']}, 总计{result['total']}")
```

### 示例3：不同解析方法对比

```python
methods = ["auto", "ocr", "txt"]
pdf_file = "document.pdf"

for method in methods:
    print(f"\n使用{method}方法解析...")
    result = pdf_parse_main(
        pdf_path=pdf_file,
        parse_method=method,
        output_dir=f"./output_{method}"
    )
    print(f"{method}方法结果: {'成功' if result else '失败'}")
```

## 📁 输出文件说明

解析完成后，会在输出目录生成以下文件：

```
output/
└── document/
    ├── document_model.json          # 模型解析数据
    ├── document_content_list.json   # 内容列表数据  
    ├── document.md                  # Markdown格式文档
    └── images/                      # 提取的图片文件
        ├── image_001.png
        ├── image_002.jpg
        └── ...
```

## 🔧 解析方法选择指南

| 解析方法 | 适用场景 | 优点 | 缺点 |
|---------|---------|------|------|
| `auto` | **通用推荐** | 自动选择最佳方法，准确度高 | 处理时间稍长 |
| `txt` | 纯文本PDF | 速度快，适合文字密集文档 | 不能处理图片和表格 |
| `ocr` | 扫描版PDF | 能处理图片化的文档 | 处理时间长，对图片质量要求高 |

## ⚠️ 注意事项

1. **网络连接**：确保网络连接稳定，API调用需要网络访问
2. **文件大小**：大文件（>50MB）处理时间较长，建议使用`ocr`方法
3. **超时设置**：默认超时为5分钟，大文件可能需要更长时间
4. **错误处理**：程序包含完善的错误处理，查看日志了解具体错误信息

## 🐛 常见问题

### Q1: "Module not found" 错误
```bash
# 解决方案：安装依赖包
pip install loguru requests
```

### Q2: API连接失败
```python
# 检查网络连接和API地址
# 确认API服务是否在线
curl https://d07031108-mineru070310-318-2zhtpekl-8000.550c.cloud/docs
```

### Q3: PDF解析失败
```python
# 尝试不同的解析方法
methods = ["auto", "txt", "ocr"]
for method in methods:
    try:
        result = pdf_parse_main(pdf_path, parse_method=method)
        if result:
            break
    except Exception as e:
        print(f"{method}方法失败: {e}")
```

### Q4: 输出文件为空
- 检查PDF文件是否损坏
- 尝试使用`ocr`方法处理扫描版PDF
- 查看详细日志了解具体错误

## 🔄 更新日志

### v1.0.0 (2024-01)
- ✅ 初始版本发布
- ✅ 支持基础PDF解析功能
- ✅ 添加批量处理功能
- ✅ 完善错误处理机制
- ✅ 详细的中文注释和文档

## 🤝 贡献指南

欢迎提交Issue和Pull Request！

1. Fork本项目
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交修改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送分支 (`git push origin feature/AmazingFeature`)
5. 开启Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

## 📞 联系方式

- 项目地址：https://github.com/[username]/minerU
- API文档：https://d07031108-mineru070310-318-2zhtpekl-8000.550c.cloud/docs

## 🙏 致谢

- 感谢 [minerU](https://github.com/opendatalab/MinerU) 项目提供的PDF解析能力
- 感谢 [FunASR](https://github.com/modelscope/FunASR) 项目提供的语音识别能力
- 感谢所有贡献者的支持

---

**⭐ 如果这个项目对你有帮助，请给个Star支持一下！** 