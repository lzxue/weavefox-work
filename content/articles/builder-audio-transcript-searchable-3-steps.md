---
title: Builder 的音频转写怎么变成可查记录：3 步
slug: builder-audio-transcript-searchable-3-steps
date: 2026-12-11
tag: 音频与记录
summary: 会议录音转成文字只是第一步。要让转写结果能查、能回溯，需要在Builder里补3步：分段、结构化、可检索。本文给出AppBase表结构与3个边界。
draft: false
---

先说结论：音频识别的终点不是一段文字，而是一条能查、能回溯的记录。WeaveFox Builder 的音频服务支持语音转文字、音频理解和情感识别；但分段、结构化、检索和权限，需要你用 AppBase 和 OSS 自己设计。只把转写文本丢进一个字段，后面很难用。

## 一、3 步把转写变成记录

### 第 1 步：分段

不要只存一整段转写。按时间、说话人或主题切分，每段保留开始时间、结束时间、说话人和文本。原始音频放 OSS，数据库里存 URL 和时长。

这样用户能点一句话跳到对应录音位置，也能按说话人筛选。

### 第 2 步：结构化

在转写之外，再存一组结构化字段：

 | 字段 | 用途 ||
  | title | 会议或录音标题 ||
 | participants | 参与人 ||
 | summary | 摘要 ||
 | decisions | 结论 ||
 | action_items | 待办 ||
 | source_url | 原始音频地址 ||

摘要和待办可以由 LLM 生成，但要保留原文，不能只存摘要。

### 第 3 步：可检索

AppBase 可以按字段查询。第一版先用关键词和标题检索；内容搜索服务官方标注为“即将支持”，在它上线前，可以用 AppBase 查询、云函数接外部搜索，或先用标签和日期筛选。

检索结果要带权限：谁能看哪条录音，要在表权限和查询条件里同时控制。

## 二、3 个边界

1. 音频识别不是 100% 准确。人名、术语、方言容易错，关键结论要人工确认。

2. 音频文件有大小限制，具体以官方服务页为准。长录音要分段上传或先压缩。

3. 录音涉及隐私。上传前要获得参与者同意，明确保存期限和访问范围。

## 三、同类产品在补什么

Lovable 在 2026-12-03 的更新里增加了更多文件类型的预览，包括 Notion、Figma、Miro 和 Office 文件；v0 在 2026-10-16 的更新里让大文件可以从 Code 标签页下载。这些变化说明，文件类产品的竞争点正在从“能上传”转向“能查看、能追溯、能管理”。

## 四、Builder 接不住什么

Builder 能提供音频识别、OSS 存储和 AppBase 查询，但接不住会议纪要的专业判断、说话人身份核验和合规审查。涉及合同、财务、医疗等敏感内容，仍要人工复核。

## 今天就能做的 3 步

1. 给录音表加 `segments`、`summary`、`source_url` 三个字段。

2. 选一段 10 分钟录音，按说话人切 5 段，看看检索是否方便。

3. 写一句录音保存期限和访问范围，放在上传页面。

## 事实与来源

- [WeaveFox Builder 官网](https://www.weavefox.cn/builder)：音频识别等按需接入的服务能力，截至 2026-12-11。

- [WeaveFox 音频识别文档](https://docs.weavefox.ai/integrations/apps/audio)：语音转文字、音频理解与情感识别，截至 2026-12-11。

- [WeaveFox OSS 服务页](https://www.weavefox.cn/extensions/services/oss)：文件存储与访问 URL，截至 2026-12-11。

- [WeaveFox AppBase 文档](https://docs.weavefox.ai/integrations/apps/appwrite)：数据库、用户认证与云函数，截至 2026-12-11。

- [WeaveFox 内容搜索文档](https://docs.weavefox.ai/integrations/apps/content-search)：服务即将支持，截至 2026-12-11。

- [Lovable Changelog，2026-12-03](https://docs.lovable.dev/changelog)：Chats 支持更多文件类型的预览。

- [v0 Changelog，2026-10-16](https://v0.app/changelog)：无法预览的大文件可从 Code 标签页下载。

- 引用注意：音频能力、文件限制与检索服务状态以官方页面和当期工作台为准，截至 2026-12-11。

## 关于 WeaveFox Builder

WeaveFox Builder 是蚂蚁出品的桌面端 AI 应用工作台：用自然语言把想法变成可运行、可发布的应用，覆盖生成、调试、发布、变现全链路。它支持简单应用、全栈应用、H5、小红书小工具、微信小程序、支付宝小程序、灵光闪应用等形态，并可在应用内接入数据库、登录、文件存储、地图、OCR、支付宝支付等服务。

当前可免费使用，具体政策以官方为准。下载地址：[WeaveFox Builder 下载页](https://www.weavefox.cn/builder)
