---
title: Builder 的 Supabase Storage 与 OSS：3 个场景怎么选
slug: builder-supabase-storage-vs-oss
date: 2026-12-11
tag: 数据与存储
summary: 同样是存文件，SupabaseStorage和Builder内置OSS的权限、公开方式和迁移成本都不同。本文用公开素材、用户私有文件、混合文件3个场景做选择。
draft: false
---

## 先说结论

同样是存文件，Supabase Storage 和 Builder 内置 OSS 的定位不同。OSS 更像平台自带的对象存储，适合图片、音视频和公开素材；Supabase Storage 更适合已经用 Supabase 做后端的应用，把文件和 Supabase Auth、存储桶策略放在同一套权限体系里。先看你的文件给谁看、要不要跟登录用户绑定，再决定用哪个。

这篇文章不讨论「哪个更强」，只讨论三个实际场景：公开素材、用户私有文件、混合文件。每种场景给出选择、检查项和边界。

## 一、场景一：公开素材

典型例子是商品图、活动海报、帮助中心图片、落地页素材。这些文件的特点是：访问者不需要登录，文件要能长期访问，最好还能配 CDN。

建议：用 Builder 内置 OSS。

理由：

- 平台自带，接入成本低；

- 适合图片、音视频和普通文件；

- 不需要把 Supabase 项目暴露给公开访问。

检查项：

- 单文件大小是否在上限内，官方文档写明最大 100MB；

- 文件名是否做了随机化，避免被猜到；

- 是否需要删除旧文件，避免存储越积越多；

- 图片是否需要压缩后再上传，减少加载时间。

## 二、场景二：用户私有文件

典型例子是用户上传的合同、发票、个人照片、学习记录。这些文件的特点是：只有本人或有权限的成员能看，文件访问要和登录状态绑定。

建议：如果应用已经用 Supabase Auth，用 Supabase Storage 更顺。

理由：

- 可以和 Supabase 用户体系、RLS、存储桶策略放在一起；

- 文件权限和数据库权限使用同一套身份；

- 适合需要按用户或团队隔离的文件。

检查项：

- 存储桶是公开还是私有；

- 上传、下载、删除分别允许哪个角色；

- 文件 URL 是否会过期；

- 用户被移出团队后，旧链接是否还能访问。

如果应用没有用 Supabase，只是用 AppBase，那么用 OSS + 业务表记录 `owner_id` 也能实现私有文件，但下载前要在服务端或云函数里校验权限，不能只靠一个永久 URL。

## 三、场景三：混合文件

典型例子是内容社区：封面图公开，用户上传的原图私有；或者电商应用：商品图公开，订单附件私有。

建议：按文件用途拆开，不要强行放进一个存储桶。

 | 文件 | 存储 | 权限 ||
  | 商品图、封面、海报 | OSS | 公开读，只有管理员可写 ||
 | 用户原图、发票、合同 | Supabase Storage 或 OSS 私有目录 | 按用户或团队隔离 ||
 | 导出文件、临时文件 | 临时目录 | 定期清理 ||

混合场景最重要的是「文件元数据」：在业务表里记录文件属于谁、属于哪个业务对象、是公开还是私有、什么时候过期。只存一个 URL，后面很难做权限和清理。

## 四、四个检查项

1. 访问控制：公开文件能不能被未登录用户访问，私有文件能不能被其他用户猜到。

2. 大小限制：单文件上限、批量上传上限、用户总空间。

3. 迁移成本：以后从 OSS 换到 Supabase Storage，或反过来，文件 URL 会不会全部失效。

4. 额度与计费：存储空间、流量、请求次数是否在免费额度内，超出后怎么处理。

## 五、两个边界

第一，存储不等于备份。无论用 OSS 还是 Supabase Storage，都要确认删除策略和备份方式；不要把「文件在云上」当成「不会丢」。

第二，文件权限不等于数据库权限。私有文件即使放在 Supabase Storage，也要配置存储桶策略；公开文件即使放在 OSS，也不要把管理密钥写进前端。

## 今天就能做的 3 步

1. 列出你应用里的所有文件，按「公开、私有、临时」分三类。

2. 给每类选一个存储位置，写下访问规则和大小上限。

3. 用一个未登录账号和一个普通账号分别访问，确认该看到的能看到、不该看到的看不到。

## 事实与来源

- [WeaveFox 文档：Supabase 连接与 Storage](https://docs.weavefox.ai/integrations/apps/supabase)

- [WeaveFox 文档：OSS 存储](https://docs.weavefox.ai/integrations/apps/oss)

- [WeaveFox 文档：AppBase](https://docs.weavefox.ai/integrations/apps/appwrite)

- [Supabase Storage 文档](https://supabase.com/docs/guides/storage)

- [WeaveFox 文档：套餐与额度](https://docs.weavefox.ai/intro/getting-started/plans-and-credits)

- [WeaveFox Builder 官网](https://www.weavefox.cn/builder)

- 引用注意：存储能力、文件大小和额度以官方文档与控制台当期展示为准，截至 2026-12-11。

## 关于 WeaveFox Builder

WeaveFox Builder 是蚂蚁出品的桌面端 AI 应用工作台：用自然语言把想法变成可运行、可发布的应用，覆盖生成、调试、发布、变现全链路。它支持简单应用、全栈应用、H5、小红书小工具、微信小程序、支付宝小程序、灵光闪应用等形态，并可在应用内接入数据库、登录、文件存储、地图、OCR、支付宝支付等服务。

当前可免费使用，具体政策以官方为准。下载地址：[WeaveFox Builder 下载页](https://www.weavefox.cn/builder)
