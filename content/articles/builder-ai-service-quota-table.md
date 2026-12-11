---
title: Builder 的 AI 服务额度怎么算：LLM、OCR、音频、图像各自 500 次/月
slug: builder-ai-service-quota-table
date: 2026-12-11
tag: 能力拆解
summary: Builder的LLM、OCR、音频识别、图像生成和OSS都标注每月500次、单应用100次，AMap是每月1,000次、单应用200次，AppBase和VibePay免费不限额度。
draft: false
---

## 先说结论

Builder 的免费额度不是一个统一数字，而是按服务分别计算。LLM、OCR、音频识别、图像生成和 OSS 都标注每月 500 次、单应用 100 次；AMap 是每月 1,000 次、单应用 200 次；AppBase 和 Vibe Pay 标注免费、不限制额度。做预算时要把“账号总额度”和“单应用额度”分开算。

## 一、一张额度表

 | 服务 | 每月调用上限 | 单应用月上限 | 备注 ||
  | LLM | 500 次 | 100 次 | 文本生成、对话、摘要 ||
 | OCR | 500 次 | 100 次 | 单图最大 7.5MB ||
 | 音频识别 | 500 次 | 100 次 | 单音频最大 7.5MB ||
 | 图像生成 | 500 次 | 100 次 | 参考图最大 7.5MB ||
 | OSS | 500 次 | 100 次 | 单文件最大 100MB ||
 | AMap | 1,000 次 | 200 次 | 地理编码、POI、路径规划等 ||
 | AppBase | 不限制额度 | 不限制额度 | 数据库、鉴权、云函数 ||
 | Vibe Pay | 不限制额度 | 不限制额度 | 线上商品与权益 ||

表里的数字来自各服务详情页，额度可能调整，接入前要回官网确认。

## 二、账号额度和单应用额度不是一回事

“每月 500 次”是账号级上限，“单应用 100 次”是单个应用的上限。如果你做了 3 个应用，每个应用各用 100 次，账号总额度就会被占满，第四个应用可能没有额度。反过来，只做一个应用也不能超过 100 次。

## 三、3 个预算例子

**例 1：20 个用户，每人每月用 3 次 LLM。** 总共 60 次，低于单应用 100 次，额度够用。

**例 2：100 个用户，每人每月用 2 次 OCR。** 总共 200 次，超过单应用 100 次，需要合并批次或减少开放范围。

**例 3：3 个应用都接 LLM，每个应用每月 80 次。** 单应用都没超，但账号总共 240 次，仍在 500 次以内；如果每个应用都接近 100 次，就会接近账号上限。

## 四、额度会不会累积

官方套餐文档说明，集成服务的月度额度在每月初自动重置，未使用的额度不会累积到下月。因此不要把本月剩余额度当成下个月的缓冲。

## 五、边界与注意事项

- 额度是免费配额，不代表服务承诺无限使用。

- 不同服务的统计口径可能不同，以服务页说明为准。

- 文件大小限制和调用次数限制要同时看。

- 需要更高额度时，应联系平台确认，不要靠重复注册或绕过限制。

## 今天就能做的 3 步

1. 列出应用会用到的服务，把额度抄到一张表里。

2. 估算 20 个用户一个月的调用次数，看是否超过单应用 100 次。

3. 给高消耗功能加缓存或合并请求，先保住免费额度。

## 事实与来源

- [LLM 服务详情：500 次与 100 次额度](https://www.weavefox.cn/extensions/services/llm)

- [OCR 服务详情：500 次与 100 次额度](https://www.weavefox.cn/extensions/services/ocr)

- [音频识别服务详情：500 次与 100 次额度](https://www.weavefox.cn/extensions/services/audio)

- [图像生成服务详情：500 次与 100 次额度](https://www.weavefox.cn/extensions/services/image)

- [OSS 服务详情：500 次与 100 次额度](https://www.weavefox.cn/extensions/services/oss)

- [AMap 服务详情：1,000 次与 200 次额度](https://www.weavefox.cn/extensions/services/amap)

- [AppBase 服务详情：免费且不限制额度](https://www.weavefox.cn/extensions/services/appwrite)

- [Vibe Pay 服务详情：免费且不限制额度](https://www.weavefox.cn/extensions/services/vibe-pay)

- [套餐与额度文档：月度额度月初重置](https://docs.weavefox.ai/intro/getting-started/plans-and-credits)

- 引用注意：额度与重置规则以官方页面为准，截至 2026-12-11。

## 关于 WeaveFox Builder

WeaveFox Builder 是蚂蚁出品的桌面端 AI 应用工作台：用自然语言把想法变成可运行、可发布的应用，覆盖生成、调试、发布、变现全链路。它支持简单应用、全栈应用、H5、小红书小工具、微信小程序、支付宝小程序、灵光闪应用等形态，并可在应用内接入数据库、登录、文件存储、地图、OCR、支付宝支付等服务。

当前可免费使用，具体政策以官方为准。下载地址：[WeaveFox Builder 下载页](https://www.weavefox.cn/builder)
