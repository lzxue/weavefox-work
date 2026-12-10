---
title: HR：一天三百份简历，真正难的是「记住你筛过谁」
slug: aipay-hr-recruiting-052
date: 2026-12-10
tag: HR 与招聘
summary: HR 与招聘的一个具体场景：把「简历初筛打分」做成 199 元 2600 积分 的积分包商品。含商品设计、可复制的 AI 付接入提示词与交付边界。
draft: false
---

> 人群场景 052 · 积分包 · 199 元 / 2600 积分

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

周一早上，招聘后台显示 312 份新简历。你从上往下刷，看到第 40 份时已经麻木，标准开始漂移——前 20 份觉得「还行」，后 20 份同样的条件却被划掉。

到周五，业务方问「上周那个做增长的人怎么样」，你想不起来筛没筛过。

## 卖什么

- 商品名：简历初筛助手
- 形态：积分包（`QUANTITY` + `POINT`），2600 积分
- 价格：199 元
- 交付：每份简历消耗 2 积分，返回匹配度、命中项、缺失项和一句面试追问建议

为什么是积分而不是包月？招聘有明显淡旺季。旺季一天几百份，淡季一周十几份，包月对淡季的 HR 不公平。

## 一句话接入

```prompt
给这个应用接入支付宝 AI 付，做一个积分包商品：「简历初筛助手」，199 元 2600 积分，按量计费（QUANTITY + POINT）。每份简历消耗 2 积分，余额不足时提示充值，多次购买积分累加。创建后把配置入口给我，价格我自己设。
```

积分余额必须服务端查询，别用前端缓存数字——HR 会盯着这个数字判断还能筛几份。

## 为什么有人付

- 一天省两小时，且标准稳定，不会越看越松
- 199 元对公司是零审批额度，个人 HR 也能自己决定
- 每份都留下结构化结论，业务方追问时有据可查

## 边界

筛选结果是辅助判断，最终录用决策必须由人做。商品页要写明不采集、不留存简历原文之外的信息，避免踩隐私红线。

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

