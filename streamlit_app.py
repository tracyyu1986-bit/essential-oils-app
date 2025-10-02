import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime

# 页面配置
st.set_page_config(
    page_title="精油产品库",
    page_icon="🌿",
    layout="wide"
)

# 数据库初始化
def init_database():
    conn = sqlite3.connect('essential_oils.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS oils (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            brand TEXT NOT NULL,
            price REAL NOT NULL,
            capacity TEXT NOT NULL,
            effects TEXT,
            ingredients TEXT,
            usage TEXT,
            notes TEXT,
            created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 检查是否有数据，如果没有则添加示例数据
    cursor.execute('SELECT COUNT(*) FROM oils')
    if cursor.fetchone()[0] == 0:
        sample_data = [
            ('薰衣草精油', 'DoTERRA', 58.0, '15ml', '舒缓放松，改善睡眠', '薰衣草花', '睡前滴2-3滴在枕头上', '温和安全，适合日常使用'),
            ('茶树精油', 'Young Living', 45.0, '15ml', '抗菌消炎，净化肌肤', '茶树叶', '稀释后涂抹患处', '刺激性较强，需稀释使用'),
            ('柠檬精油', 'Plant Therapy', 32.0, '10ml', '提神醒脑，净化空气', '柠檬皮', '加入扩香器或稀释后清洁', '光敏性，避免阳光照射'),
            ('薄荷精油', 'Aura Cacia', 28.0, '15ml', '清凉舒爽，缓解头痛', '薄荷叶', '稀释后按摩太阳穴', '孕妇和儿童慎用'),
            ('尤加利精油', 'Now Foods', 35.0, '30ml', '清洁呼吸道，驱虫', '尤加利叶', '加入热水蒸汽吸入', '浓度较高，注意稀释')
        ]
        
        cursor.executemany('''
            INSERT INTO oils (name, brand, price, capacity, effects, ingredients, usage, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', sample_data)
    
    conn.commit()
    conn.close()

# 获取所有精油数据
def get_all_oils():
    conn = sqlite3.connect('essential_oils.db')
    df = pd.read_sql_query('SELECT * FROM oils ORDER BY created_date DESC', conn)
    conn.close()
    return df

# 搜索精油
def search_oils(keyword):
    conn = sqlite3.connect('essential_oils.db')
    query = '''
        SELECT * FROM oils 
        WHERE name LIKE ? OR brand LIKE ? OR effects LIKE ? OR ingredients LIKE ?
        ORDER BY created_date DESC
    '''
    df = pd.read_sql_query(query, conn, params=[f'%{keyword}%']*4)
    conn.close()
    return df

# 添加新精油
def add_oil(name, brand, price, capacity, effects, ingredients, usage, notes):
    conn = sqlite3.connect('essential_oils.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO oils (name, brand, price, capacity, effects, ingredients, usage, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (name, brand, price, capacity, effects, ingredients, usage, notes))
    
    conn.commit()
    conn.close()

# 删除精油
def delete_oil(oil_id):
    conn = sqlite3.connect('essential_oils.db')
    cursor = conn.cursor()
    cursor.execute('DELETE FROM oils WHERE id = ?', (oil_id,))
    conn.commit()
    conn.close()

# 初始化数据库
init_database()

# 主界面
st.title("🌿 精油产品库管理系统")
st.markdown("---")

# 侧边栏导航
with st.sidebar:
    st.header("🧭 导航菜单")
    page = st.selectbox(
        "选择功能",
        ["📋 查看所有产品", "🔍 搜索产品", "➕ 添加新产品", "📊 统计概览"]
    )

# 查看所有产品
if page == "📋 查看所有产品":
    st.header("📋 所有精油产品")
    
    oils_df = get_all_oils()
    
    if not oils_df.empty:
        # 显示产品数量
        st.info(f"共有 {len(oils_df)} 种精油产品")
        
        # 显示产品列表
        for _, oil in oils_df.iterrows():
            with st.expander(f"🌿 {oil['name']} - {oil['brand']} ({oil['capacity']})"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**💰 价格：** ¥{oil['price']}")
                    st.write(f"**📦 容量：** {oil['capacity']}")
                    st.write(f"**🏷️ 品牌：** {oil['brand']}")
                    st.write(f"**⭐ 功效：** {oil['effects']}")
                
                with col2:
                    st.write(f"**🧪 成分：** {oil['ingredients']}")
                    st.write(f"**📝 使用方法：** {oil['usage']}")
                    st.write(f"**⚠️ 注意事项：** {oil['notes']}")
                    
                    # 删除按钮
                    if st.button(f"🗑️ 删除", key=f"del_{oil['id']}"):
                        delete_oil(oil['id'])
                        st.rerun()
    else:
        st.warning("暂无产品数据")

# 搜索产品
elif page == "🔍 搜索产品":
    st.header("🔍 搜索精油产品")
    
    keyword = st.text_input("🔎 输入搜索关键词 (名称、品牌、功效、成分)")
    
    if keyword:
        search_results = search_oils(keyword)
        
        if not search_results.empty:
            st.success(f"找到 {len(search_results)} 个相关产品")
            
            for _, oil in search_results.iterrows():
                with st.expander(f"🌿 {oil['name']} - {oil['brand']}"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write(f"**💰 价格：** ¥{oil['price']}")
                        st.write(f"**📦 容量：** {oil['capacity']}")
                        st.write(f"**⭐ 功效：** {oil['effects']}")
                    
                    with col2:
                        st.write(f"**🧪 成分：** {oil['ingredients']}")
                        st.write(f"**📝 使用方法：** {oil['usage']}")
                        st.write(f"**⚠️ 注意事项：** {oil['notes']}")
        else:
            st.warning("未找到相关产品")

# 添加新产品
elif page == "➕ 添加新产品":
    st.header("➕ 添加新精油产品")
    
    with st.form("add_oil_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input("🌿 产品名称*", placeholder="例如：薰衣草精油")
            brand = st.text_input("🏷️ 品牌*", placeholder="例如：DoTERRA")
            price = st.number_input("💰 价格*", min_value=0.0, step=0.1)
            capacity = st.text_input("📦 容量*", placeholder="例如：15ml")
        
        with col2:
            effects = st.text_area("⭐ 功效", placeholder="例如：舒缓放松，改善睡眠")
            ingredients = st.text_area("🧪 主要成分", placeholder="例如：薰衣草花")
            usage = st.text_area("📝 使用方法", placeholder="例如：睡前滴2-3滴在枕头上")
            notes = st.text_area("⚠️ 注意事项", placeholder="例如：温和安全，适合日常使用")
        
        submitted = st.form_submit_button("💾 保存产品", use_container_width=True)
        
        if submitted:
            if name and brand and price > 0 and capacity:
                add_oil(name, brand, price, capacity, effects, ingredients, usage, notes)
                st.success("✅ 产品添加成功！")
                st.balloons()
            else:
                st.error("❌ 请填写所有必填字段（带*号）")

# 统计概览
elif page == "📊 统计概览":
    st.header("📊 产品统计概览")
    
    oils_df = get_all_oils()
    
    if not oils_df.empty:
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("📦 总产品数", len(oils_df))
        
        with col2:
            st.metric("🏷️ 品牌数量", oils_df['brand'].nunique())
        
        with col3:
            avg_price = oils_df['price'].mean()
            st.metric("💰 平均价格", f"¥{avg_price:.1f}")
        
        with col4:
            max_price = oils_df['price'].max()
            st.metric("💎 最高价格", f"¥{max_price}")
        
        st.markdown("---")
        
        # 品牌分布
        st.subheader("🏷️ 品牌分布")
        brand_counts = oils_df['brand'].value_counts()
        st.bar_chart(brand_counts)
        
        # 价格分布
        st.subheader("💰 价格分布")
        st.histogram_chart(oils_df['price'])
        
    else:
        st.warning("暂无数据进行统计")

# 页脚
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #666;'>"
    "🌿 精油产品库管理系统 | 让天然护理更简单"
    "</div>", 
    unsafe_allow_html=True
)