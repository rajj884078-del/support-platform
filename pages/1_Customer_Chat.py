import streamlit as st
from google import genai
import sqlite3

client = genai.Client(api_key=st.secrets["GEMINI_KEY"])

conn = sqlite3.connect("business.db")
cursor = conn.cursor()

st.title("💬 Customer Support")

business_naam = st.text_input("Kis business se baat karni hai? (business ka naam):")

if business_naam:
    cursor.execute("SELECT * FROM business WHERE naam = ?", (business_naam,))
    purana = cursor.fetchall()

    if purana:
        business_data = purana[0][1]
        st.header("💬 " + business_naam + " Bot")

        if "messages" not in st.session_state:
            st.session_state.messages = []

        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.write(msg["content"])

        que = st.chat_input("Apna sawaal poocho...")

        if que:
            st.session_state.messages.append({"role": "user", "content": que})
            with st.chat_message("user"):
                st.write(que)

            conversation = ""
            for msg in st.session_state.messages:
                conversation = conversation + msg["role"] + ": " + msg["content"] + "\n"

            try:
                with st.spinner("Soch raha hu..."):
                    full_prompt = "Tum " + business_naam + " ke customer support bot ho. Sirf is business ki jaankari se jawab do:\n" + business_data + "\n\nBaat-cheet:\n" + conversation + "\nAgar jawab data mein nahi hai, politely bolo ki ye jaankari available nahi hai. Chhota jawab do."
                    ans = client.models.generate_content(
                        model="gemini-3.6-flash",
                        contents=full_prompt
                    )
                jawab = ans.text
            except:
                jawab = "Sorry, kuch problem aa gayi. Dubara try karo."

            cursor.execute("INSERT INTO chats VALUES (?, ?, ?)", (business_naam, que, jawab))
            conn.commit()

            st.session_state.messages.append({"role": "assistant", "content": jawab})
            with st.chat_message("assistant"):
                st.write(jawab)
    else:
        st.error("Ye business nahi mila. Sahi naam daalo.")