import streamlit as st
from google import genai
import sqlite3

client = genai.Client(api_key=st.secrets["GEMINI_KEY"])

conn = sqlite3.connect("business.db")
cursor = conn.cursor()
cursor.execute("CREATE TABLE IF NOT EXISTS business (naam TEXT, data TEXT)")
cursor.execute("CREATE TABLE IF NOT EXISTS chats (business TEXT, sawaal TEXT, jawab TEXT)")
conn.commit()

st.title("🏢 Business Dashboard")
st.write("Apna business setup karo aur AI support bot banao.")

business_naam = st.text_input("Apne business ka naam:")

if business_naam:
    cursor.execute("SELECT * FROM business WHERE naam = ?", (business_naam,))
    purana = cursor.fetchall()

    if purana:
        business_data = purana[0][1]
        st.success("Is business ka bot ready hai!")
        st.info("Customers ko 'customer' page pe bhejo aur business naam '" + business_naam + "' batao.")

        st.subheader("📝 Business data:")
        naya_data = st.text_area("Data edit karo:", value=business_data)
        if st.button("💾 Update karo"):
            cursor.execute("UPDATE business SET data = ? WHERE naam = ?", (naya_data, business_naam))
            conn.commit()
            st.success("Data update ho gaya!")
            st.rerun()

        st.divider()
        st.subheader("📊 Customer Chats (Dashboard)")
        cursor.execute("SELECT * FROM chats WHERE business = ?", (business_naam,))
        saari_chats = cursor.fetchall()

        st.write("Total customer messages: " + str(len(saari_chats)))

        if saari_chats:
            for chat in saari_chats:
                st.write("**Customer:** " + chat[1])
                st.write("**Bot:** " + chat[2])
                st.divider()
        else:
            st.write("Abhi tak koi customer chat nahi hui.")
    else:
        naya_data = st.text_area("Apne business ki jaankari daalo (timing, menu, services, FAQ):")
        if st.button("💾 Save Business"):
            if naya_data:
                cursor.execute("INSERT INTO business VALUES (?, ?)", (business_naam, naya_data))
                conn.commit()
                st.success("Business save ho gaya! Bot ready hai.")
                st.rerun()
            else:
                st.warning("Pehle data daalo, phir save karo.")