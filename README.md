# 简易 Streamlit 博客 (登录 / 注册 / 发文 / 评论)

这是一个用 Streamlit 写的示例博客应用，功能包括：
- 用户注册 / 登录（密码使用 bcrypt 哈希）
- 发布文章（登录用户）
- 查看文章列表与文章详情
- 对文章发表评论（登录用户）
- 数据持久化使用 SQLite（data.db）

注意与部署建议：
- 适合演示或小规模使用。若需生产环境或多实例并发，请使用外部数据库（例如：Supabase/Postgres）。
- 将该仓库推到 GitHub，然后在 https://share.streamlit.io 新建应用指向该仓库的 `app.py` 即可部署。

本地运行
1. 克隆仓库
2. 创建虚拟环境并安装依赖：
   pip install -r requirements.txt
3. 本地运行：
   streamlit run app.py

部署到 Streamlit Cloud（streamlit.io）
1. 将此仓库 push 到 GitHub。
2. 登录 https://share.streamlit.io ，New app -> Connect to GitHub -> 选择仓库和分支，填入 `app.py`，部署即可。
3. 初次运行时会在应用工作目录生成 `data.db`（SQLite），用于保存用户、文章和评论数据。

安全与扩展建议
- 当前示例使用 SQLite 和简单会话管理（st.session_state），适合教学/原型。生产请使用外部 DB、HTTPS、轮询会话失效策略、邮件验证等。
- 如果想使用外部数据库（Postgres / Supabase），可把 db.py 中的实现替换为对应 client。

Enjoy!