---
title: Builder 里的第三方登录：Supabase Auth 的 Google/GitHub 登录怎么接
slug: builder-third-party-login-supabase-oauth
date: 2026-12-11
tag: 接入与集成
summary: 第三方登录不只是多一个按钮，要处理OAuth应用、回调地址、用户表映射和登录后的RLS。本文拆Builder接SupabaseAuth的四步和三个边界。
draft: false
---

## 先说结论

Builder 里有两条登录路线：AppBase 内置用户体系，以及通过 Supabase Auth 接入邮箱密码或 Google、GitHub 等第三方登录。第三方登录看起来只是多一个按钮，实际要处理四件事：OAuth 应用注册、回调地址、用户表映射、登录后的 RLS。先把这四件事定清楚，再让 AI 生成登录页。

同类产品正在把第三方登录做得更可控。Lovable 在 2026 年 12 月 7 日的更新里，把 Sign in with Apple 改成使用开发者自己的 Apple 账号凭据，并给出密钥轮换提醒。这说明第三方登录的关键不只是「支持哪个平台」，而是凭据归谁、多久轮换、失败时怎么排查。

## 一、先选身份来源

 | 方案 | 适合 | 代价 ||
  | AppBase 内置登录 | 应用只用 Builder 内置后端，想要开箱即用 | 用户体系跟 AppBase 绑定 ||
 | Supabase Auth 邮箱密码 | 已经用 Supabase 做数据库，想自己控制用户 | 要维护 Supabase 项目和邮件配置 ||
 | Supabase Auth 第三方 OAuth | 用户更愿意用 Google、GitHub 登录 | 要注册 OAuth 应用、配回调地址 ||

如果应用还没有复杂用户体系，先用 AppBase 登录更省事。如果已经用 Supabase 存业务数据，并且希望用户身份和数据库权限在同一套系统里，再选 Supabase Auth。

## 二、OAuth 登录的四步

第一步，在 Google 或 GitHub 创建 OAuth 应用。拿到 Client ID 和 Client Secret，Secret 只放在服务端或 Supabase 配置里，不要写进前端。

第二步，配置回调地址。Supabase 会给你一个回调 URL，需要原样填到 OAuth 应用里。常见错误是本地开发、预览环境和线上环境用了不同域名，但只配了一个回调地址。

第三步，在 Builder 里连接 Supabase 项目，并让 AI 接入登录。提示词要写清楚：用哪个 OAuth 提供商、登录成功后跳哪个页面、失败时显示什么、要不要保留邮箱密码登录。

第四步，把 Supabase 用户映射到业务表。登录成功只说明「这个人是谁」，不代表「他在你的业务里是什么角色」。建议在业务表里保存 `user_id`、昵称、角色、创建时间，再用 RLS 控制他能看哪些行。

## 三、登录之后一定要接 RLS

第三方登录不是权限。用户用 Google 登录成功，只证明他拥有这个 Google 账号；他能读哪张表、改哪条记录，仍要由 RLS 决定。

最小做法：

- 每张业务表都有 `user_id` 或 `owner_id` 字段；

- 读取策略限制为 `auth.uid() = user_id`；

- 管理员角色单独判断，不要用前端隐藏按钮代替；

- 写入策略同时检查创建者和字段范围。

如果应用里有团队或组织，还要多一层成员表：用户属于哪个团队、在团队里是什么角色。不要只靠一个布尔字段 `is_admin` 解决所有权限。

## 四、三个容易忽略的边界

第一，账号合并。用户先用邮箱注册，后来又用 Google 登录，系统会不会出现两个账号？上线前要决定：按邮箱自动合并、提示用户绑定，还是禁止重复。不同选择影响数据归属，不能等用户投诉再处理。

第二，回调域名。OAuth 提供商通常要求回调地址在白名单里。预览环境、测试环境、正式环境要分别配置，不要把正式环境的 Secret 用在测试环境。

第三，退出登录。退出不只是清掉前端状态，还要让 Supabase 会话失效。如果用户被移出团队，下次刷新时 RLS 应该立即拒绝访问，而不是等会话自然过期。

## 五、给 Builder 的提示词模板

可以这样写：「用 Supabase Auth 接入 Google 登录和邮箱密码登录。登录成功后跳转到 /dashboard，失败时显示可读错误。用户表保存 user_id、昵称、邮箱、角色和创建时间。业务表按 user_id 设置 RLS，普通用户只能读写自己的记录，管理员可以读全部。退出登录时清除会话并回到登录页。」

写完后再补一句：「不要在前端保存 Client Secret；回调地址从环境配置读取。」这能减少很多安全问题。

## 今天就能做的 3 步

1. 决定用 AppBase 登录还是 Supabase Auth，写下理由。

2. 如果选 Supabase，先在一个测试项目里配好 Google 或 GitHub 回调，跑通一次登录。

3. 给业务表加 `user_id` 和 RLS，用两个账号验证互相看不到对方数据。

## 事实与来源

- [Lovable Changelog：2026-12-07 更新](https://lovable.dev/changelog)

- [WeaveFox 文档：Supabase 连接与认证](https://docs.weavefox.ai/integrations/apps/supabase)

- [WeaveFox 文档：AppBase 用户认证](https://docs.weavefox.ai/integrations/apps/appwrite)

- [Supabase Auth 文档](https://supabase.com/docs/guides/auth)

- [WeaveFox 文档：应用安全与 RLS](https://docs.weavefox.ai/features/deploy-host/security)

- [WeaveFox Builder 官网](https://www.weavefox.cn/builder)

- 引用注意：登录方式、提供商范围与配置项以官方文档和控制台当期展示为准；Lovable 的更新归其官方 changelog，截至 2026-12-11。

## 关于 WeaveFox Builder

WeaveFox Builder 是蚂蚁出品的桌面端 AI 应用工作台：用自然语言把想法变成可运行、可发布的应用，覆盖生成、调试、发布、变现全链路。它支持简单应用、全栈应用、H5、小红书小工具、微信小程序、支付宝小程序、灵光闪应用等形态，并可在应用内接入数据库、登录、文件存储、地图、OCR、支付宝支付等服务。

当前可免费使用，具体政策以官方为准。下载地址：[WeaveFox Builder 下载页](https://www.weavefox.cn/builder)
