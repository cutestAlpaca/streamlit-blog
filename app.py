import streamlit as st
import db
import auth
import datetime

st.set_page_config(page_title="简易 Streamlit 博客", layout="wide")

# 初始化 DB
db.init_db()

# -- session default --
if "user" not in st.session_state:
    st.session_state.user = None
if "page" not in st.session_state:
    st.session_state.page = "home"
if "article_id" not in st.session_state:
    st.session_state.article_id = None

# --- helpers ---
def require_login():
    if not st.session_state.user:
        st.warning("请先登录以使用此功能")
        return False
    return True

def do_logout():
    st.session_state.user = None
    st.success("已登出")

# --- sidebar ---
st.sidebar.title("导航")
page = st.sidebar.radio("页面", ["首页", "发表文章", "登录/注册", "关于"])

st.sidebar.markdown("---")
if st.session_state.user:
    st.sidebar.write(f"已登录：**{st.session_state.user['username']}**")
    if st.sidebar.button("登出"):
        do_logout()
else:
    st.sidebar.write("未登录")

# page routing
if page == "首页":
    st.session_state.page = "home"
elif page == "发表文章":
    st.session_state.page = "compose"
elif page == "登录/注册":
    st.session_state.page = "auth"
elif page == "关于":
    st.session_state.page = "about"

# --- Page: Home ---
if st.session_state.page == "home":
    st.title("简易博客 - 文章列表")
    articles = db.list_articles()
    if not articles:
        st.info("还没有文章，快去发表第一篇吧！")
    for a in articles:
        with st.container():
            st.subheader(a["title"])
            st.caption(f"作者：{a['author_name']} · {a['created_at']}")
            st.markdown(a["content"][:500] + ("..." if len(a["content"])>500 else ""))
            cols = st.columns([1,6,1])
            if cols[2].button("阅读全文", key=f"open_{a['id']}"):
                st.session_state.article_id = a["id"]
                st.session_state.page = "article"
                st.experimental_rerun()
            st.markdown("---")

# --- Page: Article detail ---
if st.session_state.page == "article" and st.session_state.article_id:
    aid = st.session_state.article_id
    article = db.get_article(aid)
    if not article:
        st.error("文章未找到")
    else:
        st.title(article["title"])
        st.caption(f"作者：{article['author_name']} · {article['created_at']}")
        st.markdown(article["content"])
        st.markdown("---")
        st.subheader("评论")
        comments = db.get_comments(aid)
        if comments:
            for c in comments:
                st.write(f"**{c['author_name']}** · {c['created_at']}")
                st.write(c["content"])
                st.markdown("---")
        else:
            st.info("还没有评论，成为第一个评论的人！")

        st.subheader("发表评论")
        if st.session_state.user:
            with st.form("comment_form", clear_on_submit=True):
                content = st.text_area("内容", height=120)
                submitted = st.form_submit_button("发布评论")
                if submitted:
                    if not content.strip():
                        st.warning("请输入评论内容")
                    else:
                        db.add_comment(article_id=aid, author_id=st.session_state.user["id"], content=content.strip())
                        st.success("评论发布成功")
                        st.experimental_rerun()
        else:
            st.info("请先登录后发表评论")

        if st.button("返回首页"):
            st.session_state.page = "home"
            st.session_state.article_id = None
            st.experimental_rerun()

# --- Page: Compose new article ---
if st.session_state.page == "compose":
    st.title("发表新文章")
    if not require_login():
        st.info("登录后即可发表文章")
    else:
        with st.form("compose_form"):
            title = st.text_input("标题")
            content = st.text_area("内容（支持 Markdown）", height=300)
            submitted = st.form_submit_button("发表")
            if submitted:
                if not title.strip() or not content.strip():
                    st.warning("标题和内容不能为空")
                else:
                    aid = db.create_article(title=title.strip(), content=content.strip(), author_id=st.session_state.user["id"])
                    st.success("文章发布成功")
                    st.session_state.article_id = aid
                    st.session_state.page = "article"
                    st.experimental_rerun()

# --- Page: Auth (login / register) ---
if st.session_state.page == "auth":
    st.title("登录 / 注册")
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("登录")
        with st.form("login_form"):
            username = st.text_input("用户名", key="login_user")
            password = st.text_input("密码", type="password", key="login_pwd")
            submitted = st.form_submit_button("登录")
            if submitted:
                ok, user = auth.login_user(username.strip(), password)
                if ok:
                    st.session_state.user = user
                    st.success(f"登录成功：{user['username']}")
                    st.experimental_rerun()
                else:
                    st.error("用户名或密码错误")
    with col2:
        st.subheader("注册")
        with st.form("reg_form"):
            r_username = st.text_input("用户名", key="reg_user")
            r_password = st.text_input("密码", type="password", key="reg_pwd")
            r_password2 = st.text_input("确认密码", type="password", key="reg_pwd2")
            submitted = st.form_submit_button("注册")
            if submitted:
                if not r_username.strip() or not r_password:
                    st.warning("用户名/密码不能为空")
                elif r_password != r_password2:
                    st.warning("两次密码不一致")
                else:
                    ok, msg = auth.register_user(r_username.strip(), r_password)
                    if ok:
                        st.success("注册成功，请登录")
                    else:
                        st.error(msg)

# --- Page: About ---
if st.session_state.page == "about":
    st.title("关于")
    st.markdown("""
    这是一个简单的 Streamlit 博客示例，演示基本的用户认证、发文、评论功能。
    部署到 Streamlit Cloud：将代码放到 GitHub，然后到 https://share.streamlit.io 新建应用并连接该仓库。
    """)

# Footer
st.sidebar.markdown("---")
st.sidebar.markdown("小提示：此示例为教学/原型用途。若用于生产，请切换到专业数据库和完善的认证流程。")
