import streamlit as st
from FSM import AlatOutdoorFSM 

st.set_page_config(page_title="Chatbot Alat Outdoor", page_icon="⛺", layout="wide") 

st.markdown(""" 
<style>
    .stMetric {
        background-color: #f0f0f0;
        border-radius: 10px;
        padding: 20px;
        margin-bottom: 20px;
    }
    .stChatMessage { padding: 10px; border-radius: 10px; margin-bottom: 10px; }
</style>
""", unsafe_allow_html=True)

if 'bot' not in st.session_state:
    st.session_state.bot = AlatOutdoorFSM()
    st.session_state.bot.history = [{"role": "assistant", "content": "Halo! Saya asisten penyewaan alat outdoor. Ketik 'menu' untuk melihat daftar alat, atau sebutkan langsung alat yang ingin Anda sewa!"}]

st.title("⛺ Chatbot Alat Outdoor")
st.markdown("Selamat datang di chatbot penyewaan alat outdoor! Cukup ketik pesan Anda di bawah ini dan tekan Enter.")

tab1, tab2 = st.tabs(["💬 Chat Pemesanan", "📋 Daftar Sewa"])

with tab1:
    col_chat, col_info = st.columns([3, 1])

    with col_info:
        st.subheader("Keranjang Anda")
        if st.session_state.bot.cart:
            total = 0
            for i, item in enumerate(st.session_state.bot.cart):
                subtotal = item['price'] * item['qty']
                total += subtotal
                st.markdown(f"**{i+1}. {item['emoji']} {item['item'].title()}**") 
                st.caption(f"{item['qty']} x Rp {item['price']:,} = Rp {subtotal:,}")
                st.divider()
            
            st.metric(label="Total", value=f"Rp {total:,}", delta=None, delta_color="off")

            if st.button("Kosongkan keranjang"): 
                st.session_state.bot.cart = []
                st.rerun() 

        else:
            st.info("Keranjang kosong.")

        st.markdown("**Status Bot:**")
        st.caption(f"`{st.session_state.bot.state.name}`")
        if st.button("Reset Sistem"):
            st.session_state.clear() 
            st.rerun()

    with col_chat:
        chat_container = st.container(height=500) 

        with chat_container:
            for message in st.session_state.bot.history:
                with st.chat_message(message["role"]):
                    st.markdown(message["content"])

        if prompt := st.chat_input("Ketik pesan Anda..."):
            st.session_state.bot.history.append({"role": "user", "content": prompt})
            
            if st.session_state.bot.state == st.session_state.bot.state.IDLE:
                 st.session_state.bot.step() 
                 
            st.session_state.bot.step(prompt)
            bot_response = st.session_state.bot.get_response() 
            
            st.session_state.bot.history.append({"role": "assistant", "content": bot_response})
            st.rerun()

with tab2:
    st.header("Daftar Sewa Anda")
    st.markdown("Di sini Anda dapat melihat semua item yang telah Anda sewa.")
    if st.session_state.bot.cart:
        total = 0
        for i, item in enumerate(st.session_state.bot.cart):
            subtotal = item['price'] * item['qty']
            total += subtotal
            st.markdown(f"**{i+1}. {item['emoji']} {item['item'].title()}**")
            st.caption(f"{item['qty']} x Rp {item['price']:,} = Rp {subtotal:,}")
            st.divider()
        st.metric(label="Total", value=f"Rp {total:,}", delta=None, delta_color="off")

        if st.button("Kosongkan keranjang (Tab 2)"):
            st.session_state.bot.cart = []
            st.rerun()
    else:
        st.info("Anda belum menyewa alat apapun.")