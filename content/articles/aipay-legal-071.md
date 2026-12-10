---
title: 法律：小客户请不起律师，但合同还是得有人看
slug: aipay-legal-071
date: 2026-12-10
tag: 法律与合规
summary: 法律与合规的一个具体场景：把「合同风险条款标注」做成 39 元 5 次 的次数包商品。含商品设计、可复制的 AI 付接入提示词与交付边界。
draft: false
---

> 人群场景 071 · 次数包 · 39 元 / 5 次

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

朋友发来一份 18 页的合作合同：「你帮我扫一眼，有没有坑？」

你扫了。付款节点写得很模糊，违约责任只约束一方，终止条款里藏着一个自动续期。你想解释清楚，但对方预算只有几百块，你也不忍心按小时报价。

这类需求多得离谱，却没人接。

## 卖什么

- 商品名：合同风险标注
- 形态：次数包（`QUANTITY` + `COUNT`），5 次
- 价格：39 元
- 交付：上传 PDF，返回风险条款清单（位置 + 为什么有风险 + 建议改法）

按次卖，是因为它是典型的一次性需求：签完就结束了，没人想订阅。

## 一句话接入

```prompt
给这个应用接入支付宝 AI 付，做一个次数包商品：「合同风险标注」，39 元 5 次，按量计费（QUANTITY + COUNT）。每次上传一份合同扣 1 次，余额不足时提示购买，多次购买累加。创建后把配置入口给我，价格我自己设。
```

上传与解析都发生在服务端，别让 PDF 直传公开地址——合同里全是敏感信息。

## 为什么有人付

- 39 元换一次「有人帮我看过」，比不看到底强
- 标注带位置，能直接拿去和对方谈
- 用完还会再来：签合同是持续发生的事

## 边界

这必须是「风险提示」，不是法律意见。商品页显著位置写明：不构成法律意见，重大交易仍需执业律师审阅。这一条不能省。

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

