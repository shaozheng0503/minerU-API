# FunASR 实时语音识别 API 使用文档

## 项目概述

FunASR 是一个开源的实时语音识别项目，支持 Docker 一键启动，具有高准确度的实时语音识别能力。

- **项目地址**: https://github.com/harry0703/AudioNotes
- **FunASR开源仓库**: https://github.com/modelscope/FunASR
- **参考文档**: https://harryai.cc/post/realtime-funasr/

## 快速部署

### Docker 部署

```bash
curl -fsSL https://harryai.cc/realtime-funasr/docker-compose.yml -o docker-compose.yml
docker-compose up
```

启动后访问：http://localhost:10096/

## 系统架构

- **10096端口**: 网页界面
- **10095端口**: WebSocket 通信端口

## API 使用说明

### 通信协议

使用 WebSocket 协议进行通信，消息格式：
- 配置参数：`JSON` 格式
- 音频数据：`bytes` 格式

### 客户端向服务端发送数据

#### 1. 首次通信 - 发送配置参数

```json
{
  "chunk_size": [5, 10, 5],
  "wav_name": "h5",
  "is_speaking": true,
  "wav_format": "pcm",
  "chunk_interval": 10,
  "itn": true,
  "mode": "2pass",
  "hotwords": "{\"阿里巴巴\":20,\"hello world\":40}"
}
```

**参数说明：**

| 参数 | 类型 | 说明 |
|------|------|------|
| `wav_name` | string | 音频文件名 |
| `wav_format` | string | 音视频文件后缀名，只支持 pcm 音频流 |
| `is_speaking` | boolean | 断句尾点标识 |
| `chunk_size` | array | 流式模型延迟配置 `[5,10,5]` 表示当前音频600ms，回看300ms，预看300ms |
| `chunk_interval` | number | 块间隔时间 |
| `itn` | boolean | 是否使用逆文本标准化，默认 true |
| `mode` | string | 模型模式，支持：`2pass`（默认）、`online`、`offline` |
| `hotwords` | string | 热词配置，JSON字符串格式 |

#### 2. 发送音频数据

直接将音频数据（移除头部信息）以 bytes 格式发送，支持 8000Hz 采样率。

#### 3. 发送结束标志

```json
{
  "is_speaking": false
}
```

### 服务端向客户端发送数据

#### 识别中结果

```json
{
  "is_final": false,
  "mode": "2pass-online",
  "text": "阿里",
  "wav_name": "h5"
}
```

#### 识别结束结果

```json
{
  "is_final": false,
  "mode": "2pass-offline",
  "stamp_sents": [
    {
      "end": 4385,
      "punc": "",
      "start": 820,
      "text_seg": "阿 里 开 源 的 语 音 识 别 真 是 太 牛 了"
    }
  ],
  "text": "阿里开源的语音识别真是太牛了",
  "timestamp": "[[820,1060],[1060,1319],[1319,1480],[1480,1760],[1760,2220],[2220,2420],[2420,2659],[2659,2820],[2820,3300],[3300,3480],[3480,3659],[3659,3820],[3820,4060],[4060,4385]]",
  "wav_name": "h5"
}
```

**返回参数说明：**

| 参数 | 说明 |
|------|------|
| `mode` | 推理模式：`2pass-online`（实时识别）、`2pass-offline`（2遍修正识别） |
| `wav_name` | 音频文件名 |
| `text` | 语音识别输出文本 |
| `is_final` | 是否为最终结果 |
| `stamp_sents` | 句子分割信息 |
| `timestamp` | 时间戳信息 |

## 模型模式说明

| 模式 | 说明 |
|------|------|
| `2pass` | **默认模式**，实时语音识别 + 句尾离线模型纠错（准确度更高） |
| `online` | 实时语音识别 |
| `offline` | 一句话识别 |

## 逆文本标准化（ITN）

ITN 将标准化文本转换为更自然的书面格式：

- `"一二三"` → `"123"`
- `"二零二四年七月二十五日"` → `"2024年7月25日"`
- `"五千七百六十三"` → `"5763"`

## 常见问题

### 浏览器录音权限问题

**问题**: "录音open失败：浏览器禁止不安全页面录音"

**解决方案**:

#### Chrome 浏览器
1. 访问 `chrome://flags/#unsafely-treat-insecure-origin-as-secure`
2. 将服务器地址（如 `http://192.168.1.170:10096/`）添加到输入框
3. 设置 `Insecure origins treated as secure` 为 `Enabled`
4. 重启浏览器

#### Edge 浏览器
1. 访问 `edge://flags/#unsafely-treat-insecure-origin-as-secure`
2. 将服务器地址添加到输入框
3. 设置 `Insecure origins treated as secure` 为 `Enabled`
4. 重启浏览器

## 注意事项

1. 首次启动需要下载 4 个模型文件，可能耗时较长
2. 音频格式仅支持 PCM，采样率 8000Hz
3. 热词格式必须为有效的 JSON 字符串
4. WebSocket 连接地址为 `ws://your-server:10095` 