---
title: 教育培训：备课到半夜，其实一半时间在重写同一份教案
slug: aipay-education-041
date: 2026-12-10
tag: 教育培训
summary: 教育培训的一个具体场景：把「教案生成」做成 49 元/月 的时长包商品。含商品设计、可复制的 AI 付接入提示词与交付边界。
draft: false
---

> 人群场景 041 · 时长包 · 49 元/月

**WeaveFox Builder**：桌面端 AI 工作台，用自然语言把想法变成可运行、可发布的应用。

![WeaveFox Builder：做出应用、接入 AI 付、发布上线](https://mdn.alipayobjects.com/dituhuiservice/afts/file/IQStSZWOwBMAAAAAcAAAAAgAetugAQFr "界面示意：左侧为对话生成的完整应用与浏览器预览，右上为「应用开发专家」中的 Vibe Pay 说明，右下为「我的应用」里的发布状态。价格与收款账户在支付宝侧配置。")

## 支付宝 AI 付支持哪些能力

- **买断 `ONE_TIME`**：一次付费，永久解锁一个功能或一份结果。
- **时长包 `ONE_TIME_DURATION`**：按 30 天 / 90 天开通，到期失效。
- **次数包 `QUANTITY` + `COUNT`**：按次扣减，用完再买。
- **积分包 `QUANTITY` + `POINT`**：多档充值，共用一份余额，按件消耗。

收费方式创建后不能修改；价格和档位在支付宝的商品配置入口设置。

![支付宝 AI 付的四种收费方式：买断、时长包、次数包、积分包](https://mdn.alipayobjects.com/dituhuiservice/afts/file/GQ0YS6dICT4AAAAAUIAAAAgAetugAQFr "买断、时长包、次数包、积分包四种计费方式；收费方式创建后不可修改，价格由你在支付宝配置入口设置。")

## 那个时刻

周三晚上十点，明天两节课。你在翻去年的教案，改日期、改例题、改板书顺序，改完还不满意——因为去年那版学生反应一般。

备课的真实成本，不在「想教什么」，而在**每节课都要重新排版一次**。这个动作每周重复十几次，做完就扔。

## 卖什么

- 商品名：课时教案助手
- 形态：时长包（`ONE_TIME_DURATION`），30 天
- 价格：49 元/月
- 交付：按课标和课时生成教案结构（目标 / 重难点 / 环节时长 / 板书 / 分层作业）

按月卖，是因为老师的需求是「每周都要」，不是「偶尔一次」。

## 一句话接入

```prompt
给这个应用接入支付宝 AI 付，做一个 30 天时长包商品：「课时教案助手」，49 元/月。付完立刻开通，期间可生成不限份教案，到期后只能查看历史教案、不能新建。创建后把配置入口给我，价格我自己设。
```

「到期只能看、不能新建」这个设计比直接锁死更友好——老师最怕的是辛苦攒的教案拿不出来。

## 为什么有人付

- 一周省下三四个小时，比 49 元贵得多
- 结构固定，改起来快：拿到的是框架，不是「替你上课」
- 一次生成本周全部课时，比一节课一节课磨更符合真实节奏

## 边界

教案不能替代教研判断。商品页要写清「生成的是结构建议，学情仍需你自己判断」，也别承诺「提升成绩」。

---

**WeaveFox Builder**：桌面端 AI 工作台，用自然语言把想法变成可运行、可发布的应用。下载地址：https://www.weavefox.cn/builder#downloads

本文涉及的 OPC 工具与 AI 付能力，统一从支付宝 AI 付官网进入：

- [支付宝 AI 付 · 工具列表](https://aipay.alipay.com/tool/list?chinfo=weavefox)


## 事实与来源

- [支付宝 AI 付 · 工具列表](https://aipay.alipay.com/tool/list?chinfo=weavefox)
- [WeaveFox Builder 下载页](https://www.weavefox.cn/builder#downloads)
- 计费方式、商品配置入口与收款规则以支付宝 AI 付官方说明为准，截至 2026-12-10。

## 关于 WeaveFox Builder

WeaveFox Builder 是蚂蚁出品的桌面端 AI 应用工作台：用自然语言把想法变成可运行、可发布的应用，覆盖生成、调试、发布、变现全链路。它支持简单应用、全栈应用、H5、小红书小工具、微信小程序、支付宝小程序、灵光闪应用等形态，并可在应用内接入数据库、登录、文件存储、地图、OCR、支付宝支付等服务。

当前可免费使用，具体政策以官方为准。下载地址：[WeaveFox Builder 下载页](https://www.weavefox.cn/builder)

#支付宝AI付 #opc #WeaveFox

